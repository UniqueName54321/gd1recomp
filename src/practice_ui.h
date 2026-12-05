#ifndef GD1_PRACTICE_UI_ABI_H
#define GD1_PRACTICE_UI_ABI_H

#include "vslots.h"

class GJGameLevel;
namespace std {
template<class C> class char_traits;
template<class T> class allocator;
template<class C,class T=char_traits<C>,class A=allocator<C> > class basic_string {
    char* internal;
public:
    ~basic_string();
    const char* c_str() const;
};
typedef basic_string<char> string;
}

// ABI-only view of the pinned Android classes. Undefined slots declare layout
// rather than engine bodies; the generated vtable is never linked or used.
namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
class CCScene;
class CCTransitionFade;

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
    CCSize(float,float);
    ~CCSize();
};
class CCRect {
    unsigned char body[88];
public:
    CCRect(float,float,float,float);
    CCRect(const CCRect&);
    ~CCRect();
};
class CCEGLView {
public:
    ROW(0)
    virtual float getScreenTop();
    CELL(1,1) CELL(1,2)
    virtual float getScreenRight();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
    CCEGLView* getOpenGLView();
    void replaceScene(CCScene*);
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
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d) CELL(4,e)
    virtual void setScale9Opacity(unsigned char);             // +0x13c
    CELL(5,0)
    virtual void setScale9Color(const ccColor3B&);              // +0x144
    CELL(5,2) CELL(5,3)
    virtual void setScale(float);                             // +0x150
    virtual bool init();
    CELL(5,6)
    virtual GJGameLevel* getLevel() const;
    CELL(5,8)
    virtual void setOpacity(unsigned char);                 // +0x164
    virtual bool getPracticeMode() const;  // PlayLayer vptr +0x168
    virtual void setColor(const ccColor3B&);
    virtual void setSize(const CCSize&);                      // +0x170
    virtual void setLabelScale(float);                        // +0x174; CCLabelBMFont::setScale
    CELL(5,e) CELL(5,f)
    CELL(6,0)
    void stopAllActions();
    void unscheduleAllSelectors();
    void removeMeAndCleanup();
    CCAction* runAction(CCAction*);
    float getScale();
    CCPoint convertToWorldSpace(const CCPoint&);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCLayer : public CCNode {};
class CCScene : public CCNode {};
class CCTransitionFade : public CCScene {
public:
    static CCTransitionFade* create(float,CCScene*,const ccColor3B&);
};
class CCSprite : public CCNode {
public:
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
    void alignItemsHorizontallyWithPadding(float);
    static CCMenu* create();
};
namespace extension {
class CCScale9Sprite : public CCNode {
public:
    virtual void setScale9Opacity(unsigned char);
    virtual void setScale9Color(const ccColor3B&);
    virtual void setSize(const CCSize&);
    static CCScale9Sprite* create(const char*,CCRect);
};
}
}

namespace practice_abi {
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
    virtual void keyBackClicked();
    CELL(0,1)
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


class CCBlockLayer : public cocos2d::CCLayer,
                     public practice_abi::Touch, public practice_abi::Accelerometer,
                     public practice_abi::Keypad, public practice_abi::Color,
                     public practice_abi::Blend {
    unsigned char gap144[0x1b0 - 0x144];
public:
    CCBlockLayer();
    virtual ~CCBlockLayer();
    virtual void customSetup();
    CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7) CELL(6,8)
    CELL(6,9) CELL(6,a)
    virtual void keyBackClicked();
    CELL(6,c) CELL(6,d)
};
class GJGameLevel {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5)
    CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    virtual std::string getLevelName() const;
    CELL(4,d) CELL(4,e) CELL(4,f)
    ROW(5) ROW(6)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4) CELL(7,5)
    CELL(7,6) CELL(7,7) CELL(7,8) CELL(7,9)
    virtual int getLevelType() const;
};
class PlayLayer : public cocos2d::CCLayer {
public:
    void togglePracticeMode(bool);
    void resetLevel();
    void resume();
    void onQuit();
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    CELL(4,f)
    ROW(5)
    virtual bool getMusicEnabled() const;
    virtual bool getFxEnabled() const;
    CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6)
    CELL(6,7) CELL(6,8) CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d)
    CELL(6,e) CELL(6,f)
    CELL(7,0) CELL(7,1)
    virtual bool getAutoCheckpoints() const;
    virtual void setAutoCheckpoints(bool);
    static GameManager* sharedState();
    void toggleMusic();
    void toggleFX();
};
class GameSoundManager {
public:
    static GameSoundManager* sharedManager();
    void playEffect(const char*,float,float,float);
};
namespace CocosDenshion {
class SimpleAudioEngine {
public:
    static SimpleAudioEngine* sharedEngine();
    void stopBackgroundMusic(bool);
};
}
class LevelEditorLayer {
public:
    static cocos2d::CCScene* scene(GJGameLevel*);
};
class TutorialLayer : public cocos2d::CCLayer {
public:
    virtual void show();
    static TutorialLayer* create();
};
class CCMenuItemSpriteExtra : public cocos2d::CCNode {
public:
    static CCMenuItemSpriteExtra* create(cocos2d::CCNode*,cocos2d::CCNode*,cocos2d::CCObject*,
                                      void (cocos2d::CCObject::*)(cocos2d::CCObject*));
};
class CCMenuItemToggler : public cocos2d::CCNode {
public:
    static CCMenuItemToggler* create(cocos2d::CCNode*,cocos2d::CCNode*,cocos2d::CCObject*,
                                    void (cocos2d::CCObject::*)(cocos2d::CCObject*));
    void toggle(bool);
};
class PauseLayer : public CCBlockLayer {
    bool optionState;
public:
    virtual ~PauseLayer();
    virtual void customSetup();
    virtual void keyBackClicked();
    static PauseLayer* create();
    void setupProgressBars();
    void onMusic();
    void onFX();
    void onPracticeMode();
    void onNormalMode();
    void onAutoCheck();
    void onResume();
    void onRestart();
    void onEdit();
    void onHelp();
    void onQuit();
};
#endif
