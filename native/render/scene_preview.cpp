#include "cocos_linux.h"
#include "gd_levels.hpp"
#include "gd10/native_scene.hpp"
#include <cocos2d.h>
#include <png.h>
#include <libxml/parser.h>
#include <libxml/tree.h>

#include <array>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <iostream>
#include <memory>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "selected_player_presentation.inc"

namespace {
using namespace cocos2d;
namespace host=gd1::cocos_linux;
constexpr int width=480,height=320;
constexpr float floor_y=90.f;
struct Options {
    std::filesystem::path apk;
    unsigned frames=0;
    int camera=-165;
};

void require(bool ok,const std::string& message) {
    if(!ok) throw std::runtime_error(message);
}
template<class N>
N number(std::string_view word) {
    N value{};
    const auto out=std::from_chars(word.data(),word.data()+word.size(),value);
    require(out.ec==std::errc() && out.ptr==word.data()+word.size(),"invalid numeric option");
    return value;
}
Options parse(int argc,char** argv) {
    Options out;
    bool camera=false,frames=false;
    for(int i=1;i<argc;++i) {
        const std::string_view k=argv[i];
        if(k=="--apk" && out.apk.empty() && i+1<argc) out.apk=argv[++i];
        else if(k=="--frames" && !frames && i+1<argc) {
            frames=true; out.frames=number<unsigned>(argv[++i]);
            require(out.frames>=1 && out.frames<=30000,"frames must be 1..30000");
        } else if(k=="--camera-x" && !camera && i+1<argc) {
            camera=true; out.camera=number<int>(argv[++i]);
            require(out.camera>=-165 && out.camera<=27000,"camera X must be -165..27000");
        } else throw std::runtime_error("unknown or incomplete option: "+std::string(k));
    }
    require(!out.apk.empty(),"--apk is required");
    return out;
}

struct Engine {
    ~Engine() { host::close(); }
};

// The old Cocos SAX1 callbacks with SAX2_MAGIC fail on the current Linux
// libxml2. Accept the pinned XML atlas's format 2 only, and perform the
// same CCSpriteFrame construction as that engine's format-2 code path.
using Fields=std::map<std::string,xmlNode*>;
bool is_element(const xmlNode* n,const char* label) {
    return n && n->type==XML_ELEMENT_NODE && xmlStrEqual(n->name,BAD_CAST label);
}
xmlNode* next_element(xmlNode* n) {
    while(n && n->type!=XML_ELEMENT_NODE) n=n->next;
    return n;
}
std::string xml_text(xmlNode* n) {
    xmlChar* text=xmlNodeGetContent(n);
    require(text!=nullptr,"missing XML atlas text");
    std::string result(reinterpret_cast<const char*>(text));
    xmlFree(text);
    return result;
}
Fields pairs(xmlNode* n) {
    require(is_element(n,"dict"),"invalid atlas dictionary");
    Fields out;
    for(auto* key=next_element(n->children);key;) {
        auto* value=next_element(key->next);
        require(is_element(key,"key") && value,"invalid atlas key/value pair");
        require(out.emplace(xml_text(key),value).second,"duplicate atlas key");
        key=next_element(value->next);
    }
    return out;
}

void register_atlas(CCTexture2D* atlas,const std::vector<std::uint8_t>& bytes) {
    require(!bytes.empty() && bytes.size()<8388608,"atlas metadata outside bounds");
    std::unique_ptr<xmlDoc,decltype(&xmlFreeDoc)> doc(
        xmlReadMemory(reinterpret_cast<const char*>(bytes.data()),static_cast<int>(bytes.size()),
                      "verified-atlas.plist",nullptr,XML_PARSE_NONET),xmlFreeDoc);
    require(doc!=nullptr,"cannot parse original atlas XML");
    auto* root=xmlDocGetRootElement(doc.get());
    require(is_element(root,"plist"),"invalid atlas plist root");
    const auto entries=pairs(next_element(root->children));
    const auto metadata=pairs(entries.at("metadata"));
    require(is_element(metadata.at("format"),"integer") && xml_text(metadata.at("format"))=="2",
            "only the original format-2 atlas is supported");
    const auto frames=pairs(entries.at("frames"));
    require(!frames.empty() && frames.size()<4096,"invalid atlas frame count");
    for(const auto& item:frames) {
        const auto data=pairs(item.second);
        const auto rotated_node=data.at("rotated");
        const bool rotated=is_element(rotated_node,"true");
        require(rotated || is_element(rotated_node,"false"),"invalid atlas rotation flag");
        const auto rect=CCRectFromString(xml_text(data.at("frame")).c_str());
        const auto offset=CCPointFromString(xml_text(data.at("offset")).c_str());
        const auto source_size=CCSizeFromString(xml_text(data.at("sourceSize")).c_str());
        auto* frame=new CCSpriteFrame();
        if(!frame->initWithTexture(atlas,rect,rotated,offset,source_size)) {
            frame->release();
            throw std::runtime_error("Cocos rejected an original atlas frame");
        }
        CCSpriteFrameCache::sharedSpriteFrameCache()->addSpriteFrame(frame,item.first.c_str());
        frame->release();
    }
}

CCTexture2D* texture_for(const gd::resources::ApkAssets& apk,const char* filename) {
    const auto bytes=apk.read(filename);
    struct Png {
        png_image image{};
        ~Png(){ png_image_free(&image); }
    } png;
    png.image.version=PNG_IMAGE_VERSION;
    require(png_image_begin_read_from_memory(&png.image,bytes.data(),bytes.size()),
            std::string("cannot decode texture header: ")+filename);
    require(png.image.width && png.image.height && png.image.width<=4096 && png.image.height<=4096,
            "texture dimensions outside preview bounds");
    png.image.format=PNG_FORMAT_RGBA;
    std::vector<unsigned char> pixels(PNG_IMAGE_SIZE(png.image));
    require(png_image_finish_read(&png.image,nullptr,pixels.data(),0,nullptr),
            std::string("cannot decode texture pixels: ")+filename);
    auto* texture=new CCTexture2D;
    if(!texture->initWithData(pixels.data(),kCCTexture2DPixelFormat_RGBA8888,
            png.image.width,png.image.height,CCSize(png.image.width,png.image.height))) {
        texture->release();
        throw std::runtime_error(std::string("Cocos texture upload failed: ")+filename);
    }
    texture->autorelease();
    return texture;
}

ccColor3B color(gd10::native_scene::Color c) { return ccc3(c.r,c.g,c.b); }

CCSprite* sprite(const std::string& name) {
    if(!CCSpriteFrameCache::sharedSpriteFrameCache()->spriteFrameByName(name.c_str()))
        throw std::runtime_error("verified atlas lacks requested sprite frame: "+name);
    auto* s=CCSprite::createWithSpriteFrameName(name.c_str());
    require(s!=nullptr,"Cocos sprite creation failed: "+name);
    return s;
}

CCSprite* tiled(CCTexture2D* texture,float viewport,float y,CCPoint anchor,ccColor3B tint,bool background) {
    auto* result=CCSprite::createWithTexture(texture);
    require(result!=nullptr,"Cocos scenery creation failed");
    ccTexParams repeat{9729,9729,10497,10497}; // original linear and repeat parameters
    texture->setTexParameters(&repeat);
    result->setAnchorPoint(anchor);
    result->setColor(tint);
    result->setPosition(ccp(0,y));
    if(background) result->setBlendFunc({1,0});
    auto rect=result->getTextureRect();
    rect.size.width*=background?2.f:static_cast<float>(std::ceil(viewport/rect.size.width)+1.f);
    result->setTextureRect(rect);
    return result;
}

struct Summary {
    std::size_t sprites=0, markers=0, visible=0;
    std::set<std::string> absent;
    CCNode* world=nullptr; // owned by the Cocos scene
};

CCScene* create_preview(const gd::resources::ApkAssets& apk,
                        const gd10::native_scene::ScenePlan& plan,int camera,Summary& summary) {
    auto* scene=CCScene::create();
    auto* atlas=texture_for(apk,"GJ_GameSheet.png");
    register_atlas(atlas,apk.read("GJ_GameSheet.plist"));
    auto* background=tiled(texture_for(apk,"game_bg_01_001.png"),width,0,
                           ccp(0,0),color(plan.settings.background),true);
    const float origin=75.f-width/2.f;
    float bgX=(origin-camera)*.1f;
    while(bgX < -512.f) bgX+=512.f;
    background->setPosition(ccp(bgX,0));
    scene->addChild(background,-1);
    auto* ground=tiled(texture_for(apk,"groundSquare_001.png"),width,floor_y,
                       ccp(0,1),color(plan.settings.ground),false);
    float groundX=origin-camera;
    while(groundX < -128.f) groundX+=128.f;
    ground->setPosition(ccp(groundX,floor_y));
    scene->addChild(ground,3);
    auto* floor=sprite("floorLine_001.png");
    floor->setPosition(ccp(width*.5f,floor_y));
    scene->addChild(floor,4);

    auto* world=CCLayer::create();
    world->setPosition(ccp(-camera,0));
    scene->addChild(world,1);
    summary.world=world;
    auto* normal=CCSpriteBatchNode::createWithTexture(atlas,29);
    auto* additive=CCSpriteBatchNode::createWithTexture(atlas,29);
    require(normal && additive,"could not create Cocos atlas batches");
    additive->setBlendFunc({770,1});
    world->addChild(normal,1);
    world->addChild(additive,0);
    auto* cache=CCSpriteFrameCache::sharedSpriteFrameCache();
    for(const auto& object:plan.objects) {
        if(object.invisible || object.editorOnly) { ++summary.markers; continue; }
        if(!cache->spriteFrameByName(object.frame.c_str())) {
            summary.absent.insert(object.frame);
            continue;
        }
        auto* node=sprite(object.frame);
        node->setPosition(ccp(object.x,object.y));
        node->setFlipX(object.flipX);
        node->setFlipY(object.flipY);
        node->setRotation(object.rotation);
        (object.blendAdditive?additive:normal)->addChild(node,object.objectZ.value_or(1));
        ++summary.sprites;
        if(object.x>=camera && object.x<camera+width && object.y>=0 && object.y<height)
            ++summary.visible;
    }

    // Original first icon presentation and starting point. This is a Cocos
    // node using the selected sprite-layer slice, not a controllable player.
    auto* player=CCNode::create();
    for(const auto* name:{"player_01_001.png","player_01_2_001.png","ship_01_001.png"})
        require(cache->spriteFrameByName(name)!=nullptr,std::string("missing original player frame ")+name);
    makeIconLayers(1,player);
    player->setPosition(ccp(0,105));
    world->addChild(player,10);
    return scene;
}

using Pixel=std::array<unsigned char,4>;
std::vector<Pixel> sample_frame(int step) {
    std::vector<Pixel> pixels;
    for(int y=3;y<height;y+=step)
        for(int x=3;x<width;x+=step) {
            Pixel pixel{};
            host::read_pixel(x,y,pixel.data());
            pixels.push_back(pixel);
        }
    return pixels;
}

}

int main(int argc,char** argv) {
    if(argc==2 && std::string_view(argv[1])=="--help") {
        std::cout<<"Usage: gd_native_n2 --apk PATH [--frames N] [--camera-x X]\n"
                   "Static Cocos preview, not a running PlayLayer. Escape exits.\n";
        return 0;
    }
    try {
        const auto opts=parse(argc,argv);
        const gd::resources::ApkAssets apk(opts.apk);
        const auto setup=gd::levels::stereo_madness(apk);
        const auto plan=gd10::native_scene::parseSetup(setup);
        require(setup.size()==35007 && plan.objects.size()==1958 && plan.settings.track==0,
                "Stereo Madness setup did not match the original metadata");
        std::string error;
        if(!host::open(width,height,error)) throw std::runtime_error(error);
        Engine engine;
        Summary summary;
        auto* scene=create_preview(apk,plan,opts.camera,summary);
        require(summary.absent.empty(),summary.absent.empty()?"":"missing verified atlas frame: "+*summary.absent.begin());
        require(summary.sprites>0,"no original record sprites were created");
        CCDirector::sharedDirector()->runWithScene(scene);

        unsigned count=0;
        std::size_t colors=0, worldPixels=0;
        while((opts.frames==0 || count<opts.frames) && host::pump_events()) {
            host::tick();
            if(count==0) {
                const auto pixels=sample_frame(opts.frames ? 7 : 13);
                colors=std::set<Pixel>(pixels.begin(),pixels.end()).size();
                require(colors>=8,"first Cocos framebuffer does not contain the expected scenery");
                // For a bounded smoke, compare the same viewport without
                // the world layer so scene and sprite draw are tested, not
                // inferred from node counts or texture upload alone.
                if(opts.frames && (summary.visible>0 || opts.camera<=0)) {
                    summary.world->setVisible(false);
                    host::tick();
                    const auto scenery=sample_frame(7);
                    for(std::size_t i=0;i<pixels.size();++i)
                        worldPixels+=pixels[i]!=scenery[i];
                    require(worldPixels>0,"world layer did not change any sampled pixels");
                    summary.world->setVisible(true);
                    host::tick();
                }
            }
            host::present();
            ++count;
        }
        require(count>0 && (!opts.frames || count==opts.frames),"preview closed before verifying requested frames");
        std::cout<<"N2 original scene: "<<plan.objects.size()<<" records; "<<summary.sprites
                 <<" Cocos object sprites, "<<summary.markers<<" hidden/editor records omitted, "
                 <<summary.visible<<" sprite centers in view\n"
                 <<"Original scenery and starting icon; "<<colors<<" sampled framebuffer colors, "
                 <<worldPixels<<" samples changed by world draw\n"
                 <<"Cocos2d-x 2.0.4 comparison backend; static preview, not PlayLayer::init or playable.\n";
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<"gd_native_n2: "<<e.what()<<'\n';
        return 1;
    }
}
