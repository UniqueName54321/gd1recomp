#pragma interface
#ifndef GD10_END_PORTAL_ABI_H
#define GD10_END_PORTAL_ABI_H
#include "vslots.h"

// Partial views for isolated ARM ABI verification. The Cocos engine
// implementations remain dependency references, not substitutes.
namespace cocos2d {
class CCPoint {
    unsigned char base[24];
public:
    float x,y;
    CCPoint();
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
};
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
struct _ccBlendFunc { unsigned src,dst; };
struct _ccBezierConfig { CCPoint endPosition,controlPoint1,controlPoint2; };
enum tCCPositionType { kCCPositionTypeFree,kCCPositionTypeRelative,kCCPositionTypeGrouped };
class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCObject {
public:
    void retain();
    void release();
};
class CCBezierTo : public CCActionInterval {
public:
    static CCBezierTo* create(float,const _ccBezierConfig&);
};
class CCEaseIn : public CCActionInterval {
public:
    static CCEaseIn* create(CCActionInterval*,float);
};
class CCSequence : public CCActionInterval {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCRotateBy : public CCActionInterval {
public:
    static CCRotateBy* create(float,float);
};
class CCDelayTime : public CCActionInterval {
public:
    static CCDelayTime* create(float);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCNode : public CCObject {
public:
    ROW(0)
    ROW(1)
    CELL(2,0) CELL(2,1) CELL(2,2)
    virtual CCNode* getParent();
    CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7) CELL(2,8)
    CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c) CELL(2,d)
    CELL(2,e) CELL(2,f) CELL(3,0) CELL(3,1) CELL(3,2)
    CELL(3,3) CELL(3,4) CELL(3,5) CELL(3,6) CELL(3,7)
    CELL(3,8) CELL(3,9) CELL(3,a)
    virtual void addChild(CCNode*);
    virtual void addChild(CCNode*,int);
    CCAction* runAction(CCAction*);
    void removeMeAndCleanup();
};
class CCLayer : public CCNode {};
class CCSpriteBatchNode : public CCNode {};
class CCSprite : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
    virtual void update(float);
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    CELL(0,a) CELL(0,b) CELL(0,c)
    virtual void setRotation(float);
    CELL(0,e) CELL(0,f) CELL(1,0)
    virtual void setScaleY(float);
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8)
    CELL(1,9) CELL(1,a) CELL(1,b)
    virtual bool isVisible();
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f) CELL(2,0) CELL(2,1) CELL(2,2)
    virtual CCNode* getParent();
    CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7) CELL(2,8)
    CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c) CELL(2,d)
    CELL(2,e) CELL(2,f) CELL(3,0) CELL(3,1) CELL(3,2)
    CELL(3,3) CELL(3,4) CELL(3,5) CELL(3,6) CELL(3,7)
    CELL(3,8) CELL(3,9) CELL(3,a)
    virtual void addChild(CCNode*);
    virtual void addChild(CCNode*,int);
    CELL(3,d) CELL(3,e) CELL(3,f) CELL(4,0) CELL(4,1)
    CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    virtual const ccColor3B& getColor();
    CELL(4,d) CELL(4,e) CELL(4,f) CELL(5,0)
    virtual void setBlendFunc(_ccBlendFunc);
    CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5) CELL(5,6)
    CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b)
    CELL(5,c) CELL(5,d) CELL(5,e) CELL(5,f) CELL(6,0)
    CELL(6,1)
    virtual void setTextureRect(const CCRect&);
    static CCSprite* createWithSpriteFrameName(const char*);
    const CCRect& getTextureRect();
};
class CCParticleSystem {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
    virtual void update(float);
    CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
    CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e)
    CELL(0,f) CELL(1,0) CELL(1,1) CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8)
    CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c) CELL(1,d)
    CELL(1,e) CELL(1,f)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4)
    CELL(6,5) CELL(6,6) CELL(6,7) CELL(6,8) CELL(6,9)
    CELL(6,a) CELL(6,b)
    virtual void setStartRadius(float);
    CELL(6,d) CELL(6,e) CELL(6,f)
    ROW(7)
    ROW(8)
    CELL(9,0) CELL(9,1) CELL(9,2) CELL(9,3) CELL(9,4)
    CELL(9,5) CELL(9,6) CELL(9,7) CELL(9,8) CELL(9,9)
    CELL(9,a) CELL(9,b) CELL(9,c) CELL(9,d)
    virtual void setPositionType(tCCPositionType);
    void stopSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {
public:
    static CCParticleSystemQuad* create(const char*);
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
    CCEGLView* getOpenGLView();
    CCSize getWinSize();
};
void CCLog(const char*,...);
}
class CCLightFlash : public cocos2d::CCNode {
public:
    CELL(3,d) CELL(3,e) CELL(3,f) CELL(4,0) CELL(4,1)
    CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a)
    virtual void setFlashP(cocos2d::CCNode*);
    CELL(4,c)
    virtual void setFlashZ(int);
    static CCLightFlash* create();
    void playEffect(cocos2d::CCPoint,cocos2d::ccColor3B,float,float,float,float,float,float,float,float,float,float,float,float,float,float,int,bool,bool,float);
};
class GameSoundManager {
public:
    static GameSoundManager* sharedManager();
    void playEffect(const char*,float,float,float);
};
class UILayer {
public:
    void disableMenu();
};
enum GhostType { FastGhost=1 };
class GameObject : public cocos2d::CCSprite {
protected:
    unsigned char _004[0x270-4];
    bool field270;
    unsigned char _271[0x280-0x271];
    cocos2d::CCParticleSystemQuad* particleSystem;
    cocos2d::CCPoint particleOffset;
    unsigned char _2a4[0x2b0-0x2a4];
    unsigned type;
    unsigned char _2b4[4];
    bool shouldSpawn;
    unsigned char _2b9[0x2f8-0x2b9];
    bool invisible;
    unsigned char _2f9[0x30c-0x2f9];
    bool dontTransform;
    unsigned char _30d[0x318-0x30d];
public:
    bool init(const char*);
    virtual void setVisible(bool);
    virtual void setPosition(const cocos2d::CCPoint&);
    cocos2d::CCParticleSystemQuad* createAndAddParticle(const char*,int);
    CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7) CELL(6,8)
    CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c) CELL(6,d) CELL(6,e) CELL(6,f)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4)
    virtual void setStartPos(cocos2d::CCPoint);
};
class PlayerObject {
public:
    ROW(0)
    CELL(1,0) CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    CELL(1,3) CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7)
    CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c)
    CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2)
    ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
    CELL(4,a) CELL(4,b)
    virtual const cocos2d::ccColor3B& getColor();
    CELL(4,d) CELL(4,e) CELL(4,f)
    ROW(5)
    ROW(6)
    ROW(7)
    ROW(8)
    ROW(9)
    CELL(a,0) CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4)
    CELL(a,5) CELL(a,6)
    virtual bool getFlyMode() const;
    void lockPlayer();
    void toggleGhostEffect(GhostType);
};
class EndPortalObject : public GameObject {
    cocos2d::CCSprite* portalSprite;
public:
    bool init();
    void triggerObject();
    void setPosition(const cocos2d::CCPoint&);
    void setVisible(bool);
};
class PlayLayer : public cocos2d::CCObject {
    unsigned char _004[0x14c-4];
    EndPortalObject* endPortal;
    unsigned char _150[0x1ec-0x150];
    PlayerObject* player;
    unsigned char _1f0[0x220-0x1f0];
    cocos2d::CCLayer* gameLayer;
public:
    ROW(0)
    ROW(1)
    CELL(2,0) CELL(2,1) CELL(2,2)
    virtual cocos2d::CCNode* getParent();
    CELL(2,4) CELL(2,5) CELL(2,6) CELL(2,7) CELL(2,8)
    CELL(2,9) CELL(2,a) CELL(2,b) CELL(2,c) CELL(2,d)
    CELL(2,e) CELL(2,f)
    ROW(3)
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4)
    virtual UILayer* getUILayer() const;
    virtual PlayerObject* getPlayer() const;
    CELL(5,7)
    virtual cocos2d::CCPoint getCameraPos() const;
    CELL(5,9) CELL(5,a) CELL(5,b)
    virtual cocos2d::CCSpriteBatchNode* getBatchNodeAdd() const;
    virtual cocos2d::CCLayer* getGameLayer() const;
    void levelComplete();
    void showCompleteEffect();
    void showCompleteText();
    void shakeCamera(float);
};
class GameManager {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
    CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};
#endif
