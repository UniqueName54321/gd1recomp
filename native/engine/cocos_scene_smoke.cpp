// Controlled Linux probe for the upstream Cocos2d-x 2.0.4 comparison engine.
#include "cocos_linux.h"
#include <cocos2d.h>

#include <array>
#include <cmath>
#include <cstring>
#include <iostream>

namespace {
class TickCounter : public cocos2d::CCNode {
public:
    void update(float dt) override { if (dt >= 0) ++updates; }
    unsigned updates = 0;
};

using Pixel = std::array<unsigned char, 4>;

bool pixel_is(int x,int y,const Pixel& expected) {
    Pixel actual{};
    gd1::cocos_linux::read_pixel(x,y,actual.data());
    for (unsigned i=0;i<actual.size();++i)
        if (std::abs(int(actual[i])-int(expected[i]))>2) {
            std::cerr<<"Unexpected Cocos pixel at "<<x<<','<<y<<": "
                <<int(actual[0])<<','<<int(actual[1])<<','<<int(actual[2])
                <<','<<int(actual[3])<<'\n';
            return false;
        }
    return true;
}

struct EngineClose {
    ~EngineClose() { gd1::cocos_linux::close(); }
};
} // namespace

int main() {
    using namespace cocos2d;
    std::string error;
    if (!gd1::cocos_linux::open(320,240,error)) {
        std::cerr<<error<<'\n';
        return 1;
    }
    EngineClose cleanup;
    if (std::strcmp(cocos2dVersion(),"cocos2d-2.0-x-2.0.4")!=0) {
        std::cerr<<"Unexpected engine revision\n";
        return 1;
    }

    const Pixel green{22,117,66,255};
    const Pixel blue{47,105,214,255};
    auto* scene=CCScene::create();
    auto* background=CCLayerColor::create(ccc4(green[0],green[1],green[2],green[3]));
    scene->addChild(background);
    auto* counter=new TickCounter;
    scene->addChild(counter);
    counter->release();
    counter->scheduleUpdate();

    // Real Cocos texture and sprite, with a deliberately simple pattern.
    std::array<unsigned char,16*16*4> rgba{};
    for (std::size_t offset=0; offset<rgba.size(); offset+=4)
        for (std::size_t channel=0;channel<blue.size();++channel)
            rgba[offset+channel]=blue[channel];
    auto* texture=new CCTexture2D;
    if (!texture->initWithData(rgba.data(),kCCTexture2DPixelFormat_RGBA8888,
                               16,16,CCSize(16,16))) {
        texture->release();
        std::cerr<<"Cocos RGBA texture creation failed\n";
        return 1;
    }
    auto* sprite=CCSprite::createWithTexture(texture);
    texture->release();
    if (!sprite) return 1;
    sprite->setPosition(ccp(48,64));
    scene->addChild(sprite,1);

    auto* director=CCDirector::sharedDirector();
    director->runWithScene(scene);
    gd1::cocos_linux::tick();
    if (!pixel_is(48,64,blue)||!pixel_is(128,64,green)) return 1;
    gd1::cocos_linux::present();

    sprite->runAction(CCMoveBy::create(0.5f,ccp(80,0)));
    const unsigned updates_at_start=counter->updates;
    // First action update establishes elapsed time; subsequent updates advance.
    for(int i=0;i<4;++i) director->getScheduler()->update(0.25f);
    if (counter->updates!=updates_at_start+4 || !(std::abs(sprite->getPositionX()-128.f)<=0.01f)) {
        std::cerr<<"Scheduler or move action failed to advance\n";
        return 1;
    }
    gd1::cocos_linux::tick();
    if (!pixel_is(48,64,green)||!pixel_is(128,64,blue)) return 1;
    gd1::cocos_linux::present();
    std::cout<<"Verified Cocos2d-x 2.0.4 scene, scheduler, move action, texture and sprite framebuffer.\n";
}
