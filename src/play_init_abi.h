#pragma interface
#ifndef GD10_PLAY_INIT_ABI_H
#define GD10_PLAY_INIT_ABI_H
#include "vslots.h"
// Separate layout view for the pinned 32-bit PlayLayer initialization TU.
namespace std {
template<class C> class char_traits;
template<class T> class allocator;
template<class C, class Tr=char_traits<C>, class A=allocator<C> >
class basic_string {
    C *storage;
public:
    basic_string(const basic_string&);
    ~basic_string();
};
typedef basic_string<char> string;
}
namespace cocos2d {
class CCPoint {
    unsigned char base[24];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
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
    CCRect(const CCRect&);
    ~CCRect();
};
class CCObject {
public:
    void retain();
};
struct _ccColor3B { unsigned char r,g,b; };
struct _ccColor4F { float r,g,b,a; };
struct _ccBlendFunc { unsigned src,dst; };
struct _ccTexParams { unsigned minFilter,magFilter,wrapS,wrapT; };
typedef _ccColor3B ccColor3B;
enum tCCPositionType { kCCPositionTypeFree };
enum CCTextAlignment { kCCTextAlignmentLeft };
class CCNode; class CCAction; class CCTexture2D;
class CCFiniteTimeAction {};
class CCTexture2D {
public:
    void setTexParameters(_ccTexParams*);
};
class CCTextureCache {
public:
    static CCTextureCache* sharedTextureCache();
    CCTexture2D* addImage(const char*);
};
class CCArray : public CCObject {
public:
    static CCArray* create();
};
class CCNode : public CCObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    CELL(1,d)
    CELL(1,e)
    CELL(1,f)
    ROW(2)
    CELL(3,0)
    CELL(3,1)
    CELL(3,2)
    CELL(3,3)
    CELL(3,4)
    CELL(3,5)
    CELL(3,6)
    CELL(3,7)
    CELL(3,8)
    CELL(3,9)
    CELL(3,a)
    CELL(3,b)
    virtual void addChild(CCNode*,int);
    float getScale();
    CCAction* runAction(CCAction*);
    void scheduleUpdate();
};
class CCLayer : public CCNode {
public:
    static CCLayer* create();
    bool init();
};
class CCSprite {
public:
    CELL(0,0)
    CELL(0,1)
    CELL(0,2)
    CELL(0,3)
    CELL(0,4)
    CELL(0,5)
    CELL(0,6)
    CELL(0,7)
    CELL(0,8)
    CELL(0,9)
    CELL(0,a)
    CELL(0,b)
    CELL(0,c)
    CELL(0,d)
    CELL(0,e)
    virtual void setScaleX(float);
    CELL(1,0)
    virtual void setScaleY(float);
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    CELL(1,d)
    CELL(1,e)
    virtual void setAnchorPoint(const CCPoint&);
    ROW(2)
    CELL(3,0)
    CELL(3,1)
    CELL(3,2)
    CELL(3,3)
    CELL(3,4)
    CELL(3,5)
    CELL(3,6)
    CELL(3,7)
    CELL(3,8)
    CELL(3,9)
    CELL(3,a)
    CELL(3,b)
    virtual void addChild(CCNode*,int);
    CELL(3,d)
    CELL(3,e)
    CELL(3,f)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    CELL(4,a)
    virtual void setOpacity(unsigned char);
    virtual const ccColor3B& getColor();
    virtual void setColor(const ccColor3B&);
    CELL(4,e)
    CELL(4,f)
    CELL(5,0)
    virtual void setBlendFunc(_ccBlendFunc);
    CELL(5,2)
    CELL(5,3)
    virtual void setScale(float);
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    CELL(5,8)
    virtual CCTexture2D* getTexture();
    CELL(5,a)
    CELL(5,b)
    CELL(5,c)
    CELL(5,d)
    CELL(5,e)
    CELL(5,f)
    CELL(6,0)
    CELL(6,1)
    virtual void setTextureRect(const CCRect&);
    static CCSprite* create(const char*);
    static CCSprite* createWithSpriteFrameName(const char*);
    const CCRect& getTextureRect();
    void setFlipX(bool);
};
class CCSpriteBatchNode {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    CELL(1,d)
    CELL(1,e)
    CELL(1,f)
    ROW(2)
    CELL(3,0)
    CELL(3,1)
    CELL(3,2)
    CELL(3,3)
    CELL(3,4)
    CELL(3,5)
    CELL(3,6)
    CELL(3,7)
    CELL(3,8)
    CELL(3,9)
    CELL(3,a)
    CELL(3,b)
    virtual void addChild(CCNode*,int);
    CELL(3,d)
    CELL(3,e)
    CELL(3,f)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    CELL(4,a)
    CELL(4,b)
    virtual void setBlendFunc(_ccBlendFunc);
    static CCSpriteBatchNode* create(CCTexture2D*,unsigned);
};
class CCParticleSystem {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0)
    CELL(5,1)
    CELL(5,2)
    CELL(5,3)
    virtual void setPosVar(const CCPoint&);
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    CELL(5,8)
    CELL(5,9)
    CELL(5,a)
    CELL(5,b)
    CELL(5,c)
    CELL(5,d)
    CELL(5,e)
    CELL(5,f)
    ROW(6)
    ROW(7)
    CELL(8,0)
    CELL(8,1)
    CELL(8,2)
    CELL(8,3)
    virtual void setStartColor(const _ccColor4F&);
    CELL(8,5)
    CELL(8,6)
    CELL(8,7)
    virtual void setEndColor(const _ccColor4F&);
    CELL(8,9)
    CELL(8,a)
    CELL(8,b)
    CELL(8,c)
    CELL(8,d)
    CELL(8,e)
    CELL(8,f)
    CELL(9,0)
    CELL(9,1)
    CELL(9,2)
    CELL(9,3)
    CELL(9,4)
    CELL(9,5)
    CELL(9,6)
    CELL(9,7)
    CELL(9,8)
    CELL(9,9)
    CELL(9,a)
    CELL(9,b)
    CELL(9,c)
    CELL(9,d)
    virtual void setPositionType(tCCPositionType);
    void stopSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {
public:
    static CCParticleSystemQuad* create(const char*);
};
class CCDelayTime : public CCFiniteTimeAction {
public:
    static CCDelayTime* create(float);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCLabelBMFont {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const CCPoint&);
    static CCLabelBMFont* create(const char*,const char*,float,CCTextAlignment,CCPoint);
};
class CCEGLView {
public:
    CELL(0,0)
    CELL(0,1)
    CELL(0,2)
    CELL(0,3)
    CELL(0,4)
    CELL(0,5)
    CELL(0,6)
    CELL(0,7)
    CELL(0,8)
    CELL(0,9)
    CELL(0,a)
    CELL(0,b)
    virtual float getScreenScaleFactor();
    virtual float getScreenScaleFactorMax();
    virtual float getScreenScaleFactorH();
    virtual float getScreenScaleFactorW();
    CELL(1,0)
    CELL(1,1)
    virtual float getScreenLeft();
    virtual float getScreenRight();
    
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCEGLView* getOpenGLView();
    CCSize getWinSize();
};
}
namespace CocosDenshion {
class SimpleAudioEngine {
public:
    static SimpleAudioEngine* sharedEngine();
    void stopBackgroundMusic(bool);
    void preloadBackgroundMusic(const char*);
};
}
class PlayLayer;
class GJGameLevel : public cocos2d::CCObject {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    virtual std::string getLevelString() const;
    CELL(5,1)
    CELL(5,2)
    CELL(5,3)
    CELL(5,4)
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    virtual int getAudioTrack() const;
    
};
class GameManager {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    CELL(4,a)
    CELL(4,b)
    CELL(4,c)
    CELL(4,d)
    CELL(4,e)
    virtual void setPlayLayer(PlayLayer*);
    ROW(5)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    CELL(6,4)
    virtual void setWasHigh(bool);
    CELL(6,6)
    virtual void setEditMode(bool);
    CELL(6,8)
    CELL(6,9)
    CELL(6,a)
    CELL(6,b)
    virtual int getPlayerFrame() const;
    CELL(6,d)
    virtual int getPlayerColor() const;
    CELL(6,f)
    virtual int getPlayerColor2() const;
    static GameManager* sharedState();
    cocos2d::ccColor3B colorForIdx(int);
    void resetMusic();
};
class LevelSettingsObject : public cocos2d::CCObject {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    virtual cocos2d::ccColor3B getStartBGColor() const;
    CELL(4,b)
    virtual cocos2d::ccColor3B getStartGColor() const;
    static LevelSettingsObject* create();
};
class PlayerObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    CELL(1,2)
    virtual void setPosition(const cocos2d::CCPoint&);
    CELL(1,4)
    CELL(1,5)
    CELL(1,6)
    CELL(1,7)
    CELL(1,8)
    CELL(1,9)
    CELL(1,a)
    CELL(1,b)
    CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e)
    CELL(1,f)
    ROW(2)
    ROW(3)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    CELL(4,a)
    CELL(4,b)
    virtual const cocos2d::ccColor3B& getColor();
    virtual void setColor(const cocos2d::ccColor3B&);
    static PlayerObject* create(int,cocos2d::CCLayer*);
    void setSecondColor(const cocos2d::ccColor3B&);
};
class GameEffectsManager : public cocos2d::CCObject {
public:
    static GameEffectsManager* create(PlayLayer*);
};
class UILayer {
public:
    static UILayer* create();
};
class AudioEffectsLayer {
public:
    static AudioEffectsLayer* create(std::string);
};
class LevelTools {
public:
    static const char* getAudioFileName(int);
    static std::string getAudioString(int);
};
class PlayLayer : public cocos2d::CCLayer {
    unsigned char _base[0x148-4];
    LevelSettingsObject* levelSettings; // 148
    void* endPortal;
    cocos2d::CCArray* checkpoints;
    int activeEnterEffect;
    cocos2d::CCSprite *background, *ground, *lowerMask, *upperMask, *lowerLine, *upperLine;
    cocos2d::CCLayer *groundLayer, *lowerLayer, *upperLayer;
    float scaledGroundWidth, scaledBackgroundWidth;
    unsigned char _184[4];
    cocos2d::CCArray *sections, *hazards, *activeObjects, *spawnTriggers;
    void* optionalObjects;
    cocos2d::CCArray *allLevelObjects, *stateObjects;
    cocos2d::CCParticleSystemQuad *glitter;
    AudioEffectsLayer *audioEffects;
    float lowerY, upperY;
    unsigned char _1b4;
    bool starting;
    unsigned char _1b6[0x1c4-0x1b6];
    int rodBallStyle;
    unsigned char _1c8[8];
    float furthestObjectX;
    cocos2d::CCLabelBMFont *attemptLabel;
    unsigned char _1d8[8];
    bool audioPaused;
    unsigned char _1e1[3];
    GameEffectsManager *effects;
    UILayer *ui;
    PlayerObject *player;
    GJGameLevel *level;
    unsigned char _1f4[0x20c-0x1f4];
    float cameraX,cameraY;
    bool hasStartMarker;
    unsigned char _215[3];
    cocos2d::CCSpriteBatchNode *normalBatch,*additiveBatch;
    cocos2d::CCLayer *gameLayer;
    unsigned char _224[3];
    bool updating;
    cocos2d::CCPoint startMarker;
    int attempts,jumps;
    float zeroField;
public:
    bool init(GJGameLevel*);
    void startGame();
    void createObjectsFromSetup(std::string);
    void updateCamera(float);
    void updateVisibility();
    void tintBackground(cocos2d::ccColor3B,float);
    void tintGround(cocos2d::ccColor3B,float);
    void toggleAudioRain(bool);
    void toggleGlitter(bool);
    void animateOutGround(bool);
    void resetLevel();
};
#endif
