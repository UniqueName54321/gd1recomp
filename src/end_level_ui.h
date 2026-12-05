#ifndef GD1_END_LEVEL_UI_ABI_H
#define GD1_END_LEVEL_UI_ABI_H

#include "vslots.h"

// ABI-only view of the pinned Android classes. Undefined slots declare layout
// rather than engine bodies; the generated vtable is never linked or used.
namespace cocos2d {
class CCObject {
public:
    CCObject* autorelease();
};
class CCPoint {
    unsigned char inherited[24];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
    CCPoint operator+(const CCPoint&) const __asm__("gd10_end_ui_point_add");
};
class CCSize {
    unsigned char inherited[24];
public:
    float width,height;
    ~CCSize();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
};
class CCString {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
};
class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCMoveTo : public CCActionInterval {
public:
    static CCMoveTo* create(float,const CCPoint&);
};
class CCEaseBounceOut : public CCActionInterval {
public:
    static CCEaseBounceOut* create(CCActionInterval*);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCActionInterval {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCFadeTo : public CCActionInterval {
public:
    static CCFadeTo* create(float,unsigned char);
};
class CCDelayTime : public CCActionInterval {
public:
    static CCDelayTime* create(float);
};
class CCNode : public CCObject {
    unsigned char state[0x128-4];
public:
    virtual void reservedCopySlot();
    virtual ~CCNode();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    CELL(1,0) CELL(1,1)
    virtual const CCPoint& getPosition();

    virtual void setPosition(const CCPoint&);                 // +0x4c
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f)
    CELL(2,0)
    virtual CCSize getContentSize();
    CELL(2,2) CELL(2,3) CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7)
    CELL(2,8) CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c) CELL(2,d) CELL(2,e) CELL(2,f)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4) CELL(3,5)
    CELL(3,6) CELL(3,7) CELL(3,8) CELL(3,9) CELL(3,a)
    virtual void addChild(CCNode*);
    virtual void addChild(CCNode*,int);
    CELL(3,d) CELL(3,e) CELL(3,f)
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setScale(float);                             // +0x150
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8)
    virtual void setOpacity(unsigned char);                 // +0x164
    virtual bool getPracticeMode() const;  // PlayLayer vptr +0x168
    CELL(5,b) CELL(5,c)
    virtual void setLabelScale(float);                        // +0x174; CCLabelBMFont::setScale
    CELL(5,e) CELL(5,f)
    CELL(6,0)
    void stopAllActions();
    CCAction* runAction(CCAction*);
    float getScale();
    CCPoint convertToWorldSpace(const CCPoint&);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    virtual void setPosition(const CCPoint&);
    static CCSprite* createWithSpriteFrameName(const char*);
};
enum CCTextAlignment { AlignLeft };
class CCLabelBMFont : public CCNode {
public:
    virtual void setLabelScale(float);
    static CCLabelBMFont* create(const char*,const char*,float,CCTextAlignment,CCPoint);
};
class CCMenu : public CCNode {
public:
    virtual void addChild(CCNode*);
    static CCMenu* create();
};
}

namespace end_ui_abi {
class Touch {
public:
    virtual ~Touch();
    CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9)
};
class Accelerometer {
public:
    CELL(0,0)
};
class Keypad {
    unsigned char state[8];
public:
    CELL(0,0) CELL(0,1)
};
class Color {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
};
class Blend {
public:
    CELL(0,0) CELL(0,1)
};
}

class GJDropDownLayer : public cocos2d::CCLayer,
                        public end_ui_abi::Touch, public end_ui_abi::Accelerometer,
                        public end_ui_abi::Keypad, public end_ui_abi::Color,
                        public end_ui_abi::Blend {
    unsigned char gap144[0x1b0-0x144];
protected:
    cocos2d::CCPoint shownPosition;
    unsigned char gap1d0[0x1f0-0x1d0];
    cocos2d::CCNode* hiddenDecoration;
    unsigned char gap1f4[4];
    cocos2d::CCLayer* panel;
    unsigned char gap1fc[4];
    cocos2d::CCMenu* menu;
public:
    GJDropDownLayer();
    virtual ~GJDropDownLayer();
    virtual void customSetup();                             // +0x184
    CELL(6,2)
    virtual void exitLayer();                               // +0x18c
    virtual void showLayer(bool);
    CELL(6,5)
    virtual void layerVisible();                            // +0x198
    CELL(6,7)
    virtual void enterAnimFinished();                       // +0x1a0
    CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d) CELL(6,e)
    bool init(const char*,float);
};
class PlayLayer : public cocos2d::CCLayer {
public:
    CELL(6,1) CELL(6,2)
    virtual int getAttempts() const;                         // +0x18c
    virtual int getJumps() const;                            // +0x190
    CELL(6,5)
    virtual float getClkTimer() const;                       // +0x198
    void onQuit();
    void fullReset();
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};
class TextArea : public cocos2d::CCSprite {
public:
    CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7)
    CELL(6,8) CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d) CELL(6,e) CELL(6,f)
    CELL(7,0)
    virtual void setLineSpace(float);                         // +0x1c4
    static TextArea* create(const char*,float,int,cocos2d::CCPoint,const char*);
    void setString(const char*);
};
class CCMenuItemSpriteExtra : public cocos2d::CCNode {
public:
    static CCMenuItemSpriteExtra* create(cocos2d::CCNode*,cocos2d::CCNode*,cocos2d::CCObject*,
                                        void (cocos2d::CCObject::*)(cocos2d::CCObject*));
};
class EndLevelLayer : public GJDropDownLayer {
public:
    virtual ~EndLevelLayer();
    virtual void exitLayer();
    virtual void showLayer(bool);
    virtual void customSetup();
    const char* getEndText();
    static EndLevelLayer* create();
    void onReplay();
    void onMenu();
};
#endif
