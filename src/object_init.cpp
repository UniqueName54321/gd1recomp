#include "object_init.h"

extern "C" bool gd10_object_string_equal(const std::string&,const std::string&);
extern "C" long gd10_object_random();
extern "C" float roundf(float);
extern "C" cocos2d::_ccColor3B gd10_object_color3(unsigned char,unsigned char,unsigned char);
extern "C" { extern int gd10_object_serial __attribute__((visibility("hidden"))); }

static const char pitFrame[] __attribute__((section(".gd_object_pit"))) = "pit_01_001.png";
static const char pitFormat[] __attribute__((section(".gd_object_pit_format"))) = "pit_%02d_001.png";

GameObject::GameObject() {}
GameObject::~GameObject() {
    if (particles)
        particles->release();
    if (glow)
        glow->release();
}

bool GameObject::init(const char* name) {
    const char* spriteFrame=name;
    if (gd10_object_string_equal(std::string(name),std::string(pitFrame)))
        spriteFrame=cocos2d::CCString::createWithFormat(pitFormat,
            static_cast<int>(roundf(static_cast<float>(gd10_object_random())/2147483648.0f*2.0f))+1)->getCString();

    bool hasDefinition=ObjectManager::instance()->getDefinition(name)!=0;
    if (hasDefinition) {
        // Definition-backed objects deliberately bypass the sprite frame initializer.
    } else {
        if (!CCSprite::initWithSpriteFrameName(spriteFrame))
            return false;
    }

    objectZ=1;
    enterEffect=0;
    frame=name;
    shouldSpawn=false;
    textureWidth=getTextureRect().width;
    textureHeight=getTextureRect().height;
    std::string rawFrame(name);
    scaleModX=1.0f;
    scaleModY=1.0f;
    int serial=gd10_object_serial;
    objectID=serial;
    gd10_object_serial=objectID+1;
    startScaleX=1.01f;
    startScaleY=1.01f;
    startRotation=0.0f;
    tint=gd10_object_color3(244,255,255);
    tintDuration=0.5f;
    setScaleX(1.01f);
    setScaleY(1.01f);
    hasGlow=false;
    return true;
}
