#ifndef GD10_PLAYER_INIT_ABI_H
#define GD10_PLAYER_INIT_ABI_H
#include "vslots.h"

// Isolated, partial ARM ABI views; not production Cocos2d class definitions.
namespace cocos2d {
class CCPoint {
    unsigned char base[24];
public:
    float x,y;
    CCPoint(float,float);
    ~CCPoint();
};
class CCRect;
struct _ccColor3B { unsigned char r,g,b; };
struct _ccColor4F { float r,g,b,a; };
struct _ccBlendFunc { unsigned src,dst; };
typedef _ccColor3B ccColor3B;
enum tCCPositionType { kCCPositionTypeFree, kCCPositionTypeRelative, kCCPositionTypeGrouped };
class CCString {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
};
class CCObject {
public:
    CCObject* autorelease();
};
class CCNode : public CCObject {
public:
    virtual void reservedCopySlot();
    virtual ~CCNode();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6)
    CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b)
    CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f) CELL(1,0)
    CELL(1,1) CELL(1,2)
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8)
    CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f)
    ROW(2)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4)
    CELL(3,5) CELL(3,6) CELL(3,7) CELL(3,8) CELL(3,9)
    CELL(3,a) CELL(3,b)
    virtual void addChild(CCNode*,int);
    CCPoint convertToNodeSpace(const CCPoint&);
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    virtual void setPosition(const CCPoint&);
    virtual void setVisible(bool);
    virtual void addChild(CCNode*,int);
    CELL(3,d) CELL(3,e) CELL(3,f)
    ROW(4)
    ROW(5)
    CELL(6,0) CELL(6,1)
    virtual void setTextureRect(const CCRect&);
    static CCSprite* createWithSpriteFrameName(const char*);
};
class CCParticleSystem : public CCNode {
public:
    CELL(3,d) CELL(3,e) CELL(3,f)
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3)
    virtual void setPosVar(const CCPoint&);
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9)
    CELL(5,a)
    virtual float getAngleVar();
    virtual void setAngleVar(float);
    CELL(5,d) CELL(5,e)
    virtual float getSpeed();
    virtual void setSpeed(float);
    virtual float getSpeedVar();
    virtual void setSpeedVar(float);
    CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6) CELL(6,7)
    CELL(6,8) CELL(6,9) CELL(6,a) CELL(6,b) CELL(6,c)
    CELL(6,d) CELL(6,e) CELL(6,f) CELL(7,0) CELL(7,1)
    CELL(7,2) CELL(7,3) CELL(7,4) CELL(7,5) CELL(7,6)
    CELL(7,7) CELL(7,8) CELL(7,9) CELL(7,a)
    virtual float getStartSize();
    virtual void setStartSize(float);
    virtual float getStartSizeVar();
    virtual void setStartSizeVar(float);
    CELL(7,f) CELL(8,0) CELL(8,1) CELL(8,2) CELL(8,3)
    virtual void setStartColor(const _ccColor4F&);
    CELL(8,5) CELL(8,6) CELL(8,7)
    virtual void setEndColor(const _ccColor4F&);
    CELL(8,9) CELL(8,a) CELL(8,b) CELL(8,c) CELL(8,d)
    CELL(8,e) CELL(8,f) CELL(9,0) CELL(9,1) CELL(9,2)
    CELL(9,3) CELL(9,4) CELL(9,5) CELL(9,6) CELL(9,7)
    CELL(9,8) CELL(9,9) CELL(9,a) CELL(9,b) CELL(9,c)
    CELL(9,d)
    virtual void setPositionType(tCCPositionType);
    void stopSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {
public:
    static CCParticleSystemQuad* create(const char*);
};
class CCMotionStreak : public CCNode {
public:
    CELL(3,d) CELL(3,e) CELL(3,f) CELL(4,0) CELL(4,1)
    CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    virtual void setBlendFunc(_ccBlendFunc);
    static CCMotionStreak* create(float,float,float,ccColor3B,const char*);
};
}

class GameObject : public cocos2d::CCSprite {
    unsigned char objectFields[0x31c-4];
public:
    GameObject();
    bool init(const char*);
};
class PlayLayer {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4)
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9)
    CELL(5,a) CELL(5,b) CELL(5,c)
    virtual cocos2d::CCLayer* getGameLayer() const;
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
class PlayerObject : public GameObject {
    GameObject* pointer_31c;                      // 31c
    unsigned char unknown320[4];
    cocos2d::CCSprite *primaryIcon, *secondaryIcon, *shipIcon;
    cocos2d::CCMotionStreak* streak;
    unsigned char unknown334[4];
    double xVelocity, jumpStart, gravity;    // 338
    bool noPortalCircle, isJumping, canJump, buttonHeld;
    unsigned char unknown354[2];
    bool countsJumps, buttonQueued;
    unsigned char unknown358;
    bool particleActive, thrustParticleActive;
    unsigned char unknown35b[0x368-0x35b];
    double yVelocity;
    unsigned char unknown370[0x388-0x370];
    unsigned state_388;
    unsigned char unknown38c[0x3b0-0x38c];
    cocos2d::CCParticleSystemQuad *particle, *shipExhaust, *shipThrust, *trailParticle;
    unsigned char unknown3c0[4];
    cocos2d::CCParticleSystemQuad *groundBurstA, *groundBurstB;
    bool flyMode, gravityFlipped, dead;
    unsigned char unknown3cf[0x410-0x3cf];
    cocos2d::CCLayer* effectsLayer;
    bool onGround;
    unsigned char unknown415[0x442-0x415];
public:
    virtual ~PlayerObject();
    static PlayerObject* create(int,cocos2d::CCLayer*);
    bool init(int,cocos2d::CCLayer*);
    void deactivateStreak();
};
typedef char VerifyPlayerSize[(sizeof(PlayerObject)==0x448)?1:-1];
#endif
