#ifndef GD10_COMPLETE_FLOW_ABI_H
#define GD10_COMPLETE_FLOW_ABI_H
#include "vslots.h"

// ARM ABI views for the completion slice; not engine implementations.
namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
struct _ccColor4F { float r,g,b,a; };
typedef _ccColor3B ccColor3B;
class CCObject {};
class CCPoint {
    unsigned char _base[24];
public:
    float x,y;
    CCPoint(float,float);
    CCPoint(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char _base[24];
public:
    float width,height;
    ~CCSize();
};
class CCEGLView {
public:
    ROW(0) CELL(1,0) CELL(1,1) CELL(1,2)
    virtual float getScreenRight();
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
    CCEGLView* getOpenGLView();
};
class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCSequence : public CCActionInterval {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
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
    CELL(1,0)
    CELL(1,1)
    virtual const CCPoint& getPosition();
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
    CCAction* runAction(CCAction*);
    void removeMeAndCleanup();
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    CELL(3,d) CELL(3,e) CELL(3,f)
    ROW(4) CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setScale(float);
    static CCSprite* createWithSpriteFrameName(const char*);
};
class CCParticleSystem : public CCNode {
public:
    CELL(3,d) CELL(3,e) CELL(3,f)
    ROW(4) ROW(5) ROW(6) ROW(7)
    CELL(8,0) CELL(8,1) CELL(8,2) CELL(8,3)
    virtual void setStartColor(const _ccColor4F&);
    CELL(8,5) CELL(8,6) CELL(8,7)
    virtual void setEndColor(const _ccColor4F&);
    CELL(8,9) CELL(8,a) CELL(8,b) CELL(8,c) CELL(8,d) CELL(8,e) CELL(8,f)
    ROW(9)
    virtual void setAutoRemoveOnFinish(bool);
};
class CCParticleSystemQuad : public CCParticleSystem {
public:
    static CCParticleSystemQuad* create(const char*);
};
class CCScaleTo : public CCActionInterval {
public:
    static CCScaleTo* create(float,float);
    static CCScaleTo* create(float,float,float);
};
class CCEaseElasticOut : public CCActionInterval {
public:
    static CCEaseElasticOut* create(CCActionInterval*,float);
};
class CCEaseIn : public CCActionInterval {
public:
    static CCEaseIn* create(CCActionInterval*,float);
};
class CCHide : public CCFiniteTimeAction {
public:
    static CCHide* create();
};
void CCLog(const char*,...);
}
enum CircleMode { kCircleModeDefault, kCircleModeCompletion };
class CCCircleWave {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0)
    virtual void setColor(cocos2d::ccColor3B);
    CELL(5,2)
    virtual void setPosition(cocos2d::CCPoint);
    CELL(5,4)
    virtual void setCircleMode(CircleMode);
    CELL(5,6)
    virtual void setLineWidth(int);
    static CCCircleWave* create(float,float,float,bool);
};
class EndPortalObject {
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
};
class PlayerObject {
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
    virtual const cocos2d::ccColor3B& getColor();
};
class EndLevelLayer {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    virtual void showLayer(bool);
    static EndLevelLayer* create();
};
class GJGameLevel {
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
    virtual int getLevelID() const;
    CELL(4,b)
    CELL(4,c)
    CELL(4,d)
    CELL(4,e)
    CELL(4,f)
    ROW(5)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    CELL(6,4)
    virtual void setIsVerified(bool);
    CELL(6,6)
    CELL(6,7)
    CELL(6,8)
    CELL(6,9)
    CELL(6,a)
    CELL(6,b)
    CELL(6,c)
    CELL(6,d)
    CELL(6,e)
    CELL(6,f)
    CELL(7,0)
    CELL(7,1)
    CELL(7,2)
    CELL(7,3)
    CELL(7,4)
    CELL(7,5)
    CELL(7,6)
    CELL(7,7)
    CELL(7,8)
    CELL(7,9)
    virtual int getLevelType() const;
    void savePercentage(int,bool);
};
class GameManager {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    CELL(6,0)
    CELL(6,1)
    CELL(6,2)
    CELL(6,3)
    CELL(6,4)
    CELL(6,5)
    CELL(6,6)
    CELL(6,7)
    CELL(6,8)
    CELL(6,9)
    CELL(6,a)
    CELL(6,b)
    CELL(6,c)
    CELL(6,d)
    virtual int getPlayerColor() const;
    CELL(6,f)
    virtual int getPlayerColor2() const;
    static GameManager* sharedState();
    void reportPercentageForLevel(int,int,bool);
    cocos2d::ccColor3B colorForIdx(int);
};
class GameStatsManager {
public:
    static GameStatsManager* sharedState();
    void completedLevel(int,bool);
};

class PlayLayer : public cocos2d::CCLayer {
    unsigned char _base[0x14c-4];
    EndPortalObject* endPortal;
    unsigned char _150[0x1e0-0x150];
    bool completionLocked;
    unsigned char _1e1[0x1ec-0x1e1];
    PlayerObject* player;
    GJGameLevel* level;
    unsigned char _1f4[0x20c-0x1f4];
    float cameraX,cameraY;
    bool hasStartMarker,practiceMode;
    unsigned char _216[0x220-0x216];
    cocos2d::CCLayer* gameLayer;
public:
    void levelComplete();
    void showCompleteEffect();
    void showCompleteText();
    void spawnCircle();
    void spawnFirework();
    void showEndLayer();
};
#endif
