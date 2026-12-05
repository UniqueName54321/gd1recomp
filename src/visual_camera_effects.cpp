#include "vslots.h"

// These partial ABI views are isolated from the other verification bundles.
namespace cocos2d {
class CCPoint {
    unsigned char base[24];
public:
    float x,y;
    CCPoint();
    CCPoint(float,float);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char base[24];
public:
    float width,height;
    ~CCSize();
};
class CCRect {
    unsigned char base[80];
public:
    float width,height;
};
class CCObject {};
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
struct _ccBlendFunc { unsigned src,dst; };

class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCDelayTime : public CCFiniteTimeAction {
public:
    static CCDelayTime* create(float);
};
class CCMoveTo : public CCFiniteTimeAction {
public:
    static CCMoveTo* create(float,const CCPoint&);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCFiniteTimeAction {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCNode : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
    CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b)
    CELL(0,c) CELL(0,d) CELL(0,e)
    virtual void setScaleX(float);
    virtual float getScaleY();
    virtual void setScaleY(float);
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4) CELL(3,5)
    CELL(3,6) CELL(3,7) CELL(3,8) CELL(3,9) CELL(3,a) CELL(3,b)
    virtual void addChild(CCNode*,int);
    CCAction* runAction(CCAction*);
    void removeMeAndCleanup();
};
class CCSprite : public CCNode {
public:
    virtual void setScaleX(float);
    virtual float getScaleY();
    virtual void setScaleY(float);
    virtual void setPosition(const CCPoint&);
    CELL(3,d) CELL(3,e) CELL(3,f)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5)
    CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    CELL(4,c)
    virtual void setColor(const ccColor3B&);
    CELL(4,e) CELL(4,f) CELL(5,0)
    virtual void setBlendFunc(_ccBlendFunc);
    static CCSprite* create(const char*);
    const CCRect& getTextureRect();
    void setFlipY(bool);
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
};
}

class PlayLayer : public cocos2d::CCNode {
    unsigned char beforeShake[0x1d8-4];
    bool shakingCamera;
    unsigned char pad[3];
    float shakeOffset;
public:
    void stopCameraShake();
    void shakeCamera(float);
    void playGravityEffect(bool);
};

using namespace cocos2d;
extern "C" ccColor3B gd10_init_color3(unsigned char,unsigned char,unsigned char);
static const char overlayTexture[] __attribute__((section(".gd_visual_gravity_overlay"))) = "gravityOverlay.png";

void PlayLayer::shakeCamera(float duration) {
    shakingCamera=true;
    shakeOffset=3.0f;
    runAction(CCSequence::create(CCDelayTime::create(duration),
        CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::stopCameraShake)),0));
}

void PlayLayer::playGravityEffect(bool inverted) {
    CCSize size=CCDirector::sharedDirector()->getWinSize();
    CCSprite* overlay=CCSprite::create(overlayTexture);
    overlay->setBlendFunc((_ccBlendFunc){770,1});
    overlay->setScaleX(size.width/overlay->getTextureRect().width);
    overlay->setScaleY(2.5f);
    float halfHeight=overlay->getTextureRect().height*overlay->getScaleY()/2.0f;
    CCPoint top(size.width/2.0f,size.height+halfHeight);
    CCPoint bottom(size.width/2.0f,-halfHeight);
    float duration=0.4f;
    CCPoint start;
    CCPoint end;
    ccColor3B color;
    if (inverted) {
        start=bottom;
        end=top;
        color.r=255;
        color.g=255;
        color.b=0;
    } else {
        start=top;
        end=bottom;
        overlay->setFlipY(true);
        color=gd10_init_color3(0,255,255);
    }
    addChild(overlay,0);
    overlay->setPosition(start);
    overlay->setColor(color);
    CCMoveTo* sweep=CCMoveTo::create(duration,end);
    CCCallFunc* remove=CCCallFunc::create(overlay,
        static_cast<void (CCObject::*)()>(&CCNode::removeMeAndCleanup));
    CCSequence* action=CCSequence::create(sweep,remove,0);
    overlay->runAction(action);
}
