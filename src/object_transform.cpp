#include "vslots.h"

// Isolated ARM ABI view; collision modifiers are not sprite scale.
namespace std {
template<class T> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class C,class T=char_traits<C>,class A=allocator<C> > class basic_string {
    C* storage;
public:
    basic_string(const C*,const A& = A());
    ~basic_string();
    unsigned find(const C*,unsigned) const;
    const C* c_str() const;
};
typedef basic_string<char> string;
}
namespace cocos2d {
class CCPoint {
    unsigned char prefix[24];
public:
    float x,y;
    CCPoint(float,float);
    ~CCPoint();
    CCPoint operator+(const CCPoint&) const __asm__("gd10_level_point_add");
};

class CCRect {
    unsigned char prefix[80];
public:
    float width,height;
};
class CCObject {
public:
    void retain();
};
class CCNode : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6)
    CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c)
    virtual void setRotation(float);
    CELL(0,e)
    virtual void setScaleX(float);
    CELL(1,0)
    virtual void setScaleY(float);
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CCPoint convertToWorldSpace(const CCPoint&);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCSprite : public CCNode {
public:
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9) CELL(1,a)
    CELL(1,b) CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5)
    CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)
    virtual void setOpacity(unsigned char);
    CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5)
    CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a)
    virtual void setPosition(const CCPoint&);
    virtual void setRotation(float);
    const CCRect& getTextureRect();
    void setFlipX(bool);
    void setFlipY(bool);
    static CCSprite* createWithSpriteFrameName(const char*);
};
class CCParticleSystemQuad : public CCNode {};
class CCLayer : public CCNode {};
}
using namespace cocos2d;

class PlayLayer {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5)
    CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)
    virtual void setOpacity(unsigned char);
    CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5) CELL(5,6)
    CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b) CELL(5,c)
    virtual CCLayer* getGameLayer() const;
};

class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    CELL(4,f)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5)
    CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b) CELL(5,c) CELL(5,d)
    CELL(5,e) CELL(5,f)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5)
    virtual bool getEditMode() const;
    static GameManager* sharedState();
};

class GameObject : public CCSprite {
    unsigned char beforeGlow[0x26c-4];
    CCSprite* glow;
    unsigned char beforeHasGlow[0x27d-0x270];
    bool hasGlow;
    unsigned char beforeParticle[0x280-0x27e];
    CCParticleSystemQuad* particle;
    CCPoint particleOffset;
    float scaleModX,scaleModY;
    unsigned char beforeFrameName[0x2dc-0x2ac];
    std::string frameName;
    unsigned char beforeKey[0x308-0x2e0];
    int objectKey;
public:
    virtual void slot_00();
    void setPosition(const CCPoint&);
    void setRotation(float);
    void setFlipX(bool);
    void setFlipY(bool);
    void customScaleMod(const char*);
    void addGlow();
};

void GameObject::setPosition(const CCPoint& position) {
    CCSprite::setPosition(position);
    if (particle) {
        particle->setPosition(reinterpret_cast<CCNode*>(
            GameManager::sharedState()->getPlayLayer()->getGameLayer())->convertToNodeSpace(
            reinterpret_cast<CCNode*>(this)->convertToWorldSpace(
                CCPoint(getTextureRect().width/2.0f,getTextureRect().height/2.0f)+particleOffset)));
    }
    if (glow) glow->setPosition(position);
}

void GameObject::setRotation(float rotation) {
    CCSprite::setRotation(rotation);
    if (glow) glow->setRotation(rotation);
    if (particle) particle->setRotation(rotation);
}

void GameObject::setFlipX(bool flip) {
    CCSprite::setFlipX(flip);
    if (glow) glow->setFlipX(flip);
    if (particle) particle->setScaleX(flip?-1.0f:1.0f);
}

void GameObject::setFlipY(bool flip) {
    CCSprite::setFlipY(flip);
    if (glow) glow->setFlipY(flip);
    if (particle) particle->setScaleY(flip?-1.0f:1.0f);
}

#define OBJECT_LITERAL(name,text) \
    static const char name[] __attribute__((section(".gd_object_transform_" #name))) = text
OBJECT_LITERAL(spike,"spike");
OBJECT_LITERAL(pit,"pit");
OBJECT_LITERAL(bump,"bump_01_001.png");
OBJECT_LITERAL(ring,"ring_01_001.png");
OBJECT_LITERAL(suffix,"_001.png");
OBJECT_LITERAL(glowSuffix,"_glow_001.png");
#undef OBJECT_LITERAL
extern "C" bool gd10_object_string_equal(const std::string&,const std::string&);
extern "C" const char* gd10_object_replace_suffix(const char*,const char*,const char*);

void GameObject::customScaleMod(const char* frame) {
    std::string name(frame);
    if (name.find(spike,0)!=static_cast<unsigned>(-1)) {
        scaleModX=0.2f;
        scaleModY=0.4f;
    } else if (name.find(pit,0)!=static_cast<unsigned>(-1)) {
        scaleModY=0.4f;
        scaleModX=0.3f;
    } else if (gd10_object_string_equal(std::string(frame),std::string(bump))) {
        scaleModX=0.2f;
        scaleModY=0.6f;
    } else if (gd10_object_string_equal(std::string(frame),std::string(ring))) {
        scaleModX=1.2f;
        scaleModY=1.2f;
    }
}

void GameObject::addGlow() {
    if (GameManager::sharedState()->getEditMode()) return;
    switch (objectKey) {
        case 1: case 2: case 3: case 4: case 6: case 7: case 8:
        case 35: case 39: case 40: case 44: {
            hasGlow=true;
            const char* glowFrame=gd10_object_replace_suffix(frameName.c_str(),suffix,glowSuffix);
            glow=CCSprite::createWithSpriteFrameName(glowFrame);
            glow->retain();
            glow->setPosition(reinterpret_cast<CCNode*>(this)->getPosition());
            glow->setOpacity(255);
            break;
        }
    }
}
