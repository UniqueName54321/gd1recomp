#include "vslots.h"

// Partial ABI view for PlayLayer's original color-action helpers. This
// translation unit does not instantiate any of these classes.
namespace cocos2d {
struct _ccColor3B { unsigned char r, g, b; };
typedef _ccColor3B ccColor3B;
class CCNode;
class CCObject {};
class CCPoint {
    unsigned char base[24];
public:
    float x, y;
    CCPoint(float,float);
    ~CCPoint();
};
class CCEGLView {
public:
    ROW(0)
    virtual float getScreenTop();
    virtual float getScreenBottom();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCEGLView *getOpenGLView();
};
class CCAction {
public:
    void setTag(int);
};
class CCTintTo : public CCAction {
public:
    static CCTintTo *create(float, unsigned char, unsigned char, unsigned char);
};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCMoveTo : public CCActionInterval {
public:
    static CCMoveTo *create(float,const CCPoint&);
};
class CCEaseInOut : public CCActionInterval {
public:
    static CCEaseInOut *create(CCActionInterval*,float);
};
class CCDelayTime : public CCActionInterval {
public:
    static CCDelayTime *create(float);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc *create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCActionInterval {
public:
    static CCSequence *create(CCFiniteTimeAction*,...);
};
class CCFadeOut : public CCActionInterval {
public:
    static CCFadeOut *create(float);
};
class CCNode : public CCObject {
public:
    ROW(0) CELL(1,0) CELL(1,1) CELL(1,2)
    virtual void setPosition(const CCPoint&);
    void stopAllActions();
    void stopActionByTag(int);
    CCAction *runAction(CCAction *);
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c)
    virtual void setColor(const ccColor3B&);
};
}

class PlayLayer : public cocos2d::CCObject {
    unsigned char unknown000[0x158];
    cocos2d::CCSprite *background;
    cocos2d::CCSprite *ground;
    cocos2d::CCSprite *groundOverlay1;
    cocos2d::CCSprite *groundOverlay2;
    cocos2d::CCSprite *groundDecoration1;
    cocos2d::CCSprite *groundDecoration2;
    unsigned char unknown170[4];
    cocos2d::CCLayer *lowerGround;
    cocos2d::CCLayer *upperGround;
    unsigned char unknown17c[8];
    bool groundEnabled;
    unsigned char unknown185[0x1c8-0x185];
    cocos2d::ccColor3B groundColor;
    unsigned char unknown1cb[0x224-0x1cb];
    cocos2d::ccColor3B backgroundColor;
public:
    void animateOutGround(bool immediately);
    void animateOutGroundFinished();
    void tintBackground(cocos2d::ccColor3B color, float duration);
    void tintGround(cocos2d::ccColor3B color, float duration);
};

void PlayLayer::tintBackground(cocos2d::ccColor3B color, float duration) {
    background->stopAllActions();
    backgroundColor = color;
    if (duration > 0.0f) {
        cocos2d::CCTintTo *tint = cocos2d::CCTintTo::create(duration, color.r, color.g, color.b);
        background->runAction(tint);
    } else {
        background->setColor(color);
    }
}

void PlayLayer::tintGround(cocos2d::ccColor3B color, float duration) {
    ground->stopAllActions();
    groundOverlay1->stopActionByTag(3);
    groundOverlay2->stopActionByTag(3);
    groundColor = color;

    if (duration > 0.0f) {
        cocos2d::CCTintTo *tint = cocos2d::CCTintTo::create(duration, color.r, color.g, color.b);
        ground->runAction(tint);
        cocos2d::CCTintTo *overlay1 = cocos2d::CCTintTo::create(duration, color.r, color.g, color.b);
        overlay1->setTag(3);
        groundOverlay1->runAction(overlay1);
        cocos2d::CCTintTo *overlay2 = cocos2d::CCTintTo::create(duration, color.r, color.g, color.b);
        overlay2->setTag(3);
        groundOverlay2->runAction(overlay2);
    } else {
        ground->setColor(color);
        groundOverlay1->setColor(color);
        groundOverlay2->setColor(color);
    }
}

void PlayLayer::animateOutGround(bool immediately) {
    groundEnabled = false;
    cocos2d::CCPoint bottom(0.0f, cocos2d::CCDirector::sharedDirector()->getOpenGLView()->getScreenBottom() - 2.0f);
    cocos2d::CCPoint top(0.0f, cocos2d::CCDirector::sharedDirector()->getOpenGLView()->getScreenTop() + 2.0f);
    if (immediately) {
        lowerGround->stopAllActions();
        upperGround->stopAllActions();
        animateOutGroundFinished();
        lowerGround->setPosition(bottom);
        upperGround->setPosition(top);
    } else {
        cocos2d::CCActionInterval *lowerMove = cocos2d::CCMoveTo::create(0.4f, bottom);
        lowerMove = cocos2d::CCEaseInOut::create(lowerMove, 1.5f);
        cocos2d::CCActionInterval *upperMove = cocos2d::CCMoveTo::create(0.4f, top);
        upperMove = cocos2d::CCEaseInOut::create(upperMove, 1.5f);
        cocos2d::CCDelayTime *delay = cocos2d::CCDelayTime::create(0.6f);
        cocos2d::CCCallFunc *complete = cocos2d::CCCallFunc::create(
            this, static_cast<void (cocos2d::CCObject::*)()>(&PlayLayer::animateOutGroundFinished));
        cocos2d::CCSequence *sequence = cocos2d::CCSequence::create(delay, complete, 0);
        lowerGround->runAction(lowerMove);
        upperGround->runAction(upperMove);
        lowerGround->runAction(sequence);
        groundOverlay1->stopAllActions();
        groundOverlay2->stopAllActions();
        groundOverlay1->runAction(cocos2d::CCFadeOut::create(0.4f));
        groundOverlay2->runAction(cocos2d::CCFadeOut::create(0.4f));
        groundDecoration1->stopAllActions();
        groundDecoration2->stopAllActions();
        groundDecoration1->runAction(cocos2d::CCFadeOut::create(0.4f));
        groundDecoration2->runAction(cocos2d::CCFadeOut::create(0.4f));
    }
}
