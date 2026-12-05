#ifndef GD1_PLAYER_DEATH_ABI_H
#define GD1_PLAYER_DEATH_ABI_H
#include "vslots.h"

// The declarations here describe only the ABI slots and fields used by the
// death/reset code. They do not define complete engine classes.
class PlayLayer;
class PlayerObject;
enum GhostType { NoGhost = 0 };
enum GJLevelType { ReportedLevel = 1 };

namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
struct _ccColor4F { float r,g,b,a; };
enum tCCPositionType { Grouped = 2 };

class CCPoint {
    unsigned char inherited[0x18];
public:
    float x,y;
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};

class CCObject {};
class CCAction {
public:
    void setTag(int);
};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCFadeTo : public CCActionInterval {
public:
    static CCFadeTo* create(float,unsigned char);
};
class CCBlink : public CCActionInterval {
public:
    static CCBlink* create(float,unsigned);
};
class CCShow : public CCFiniteTimeAction {
public:
    static CCShow* create();
};
class CCDelayTime : public CCActionInterval {
public:
    static CCDelayTime* create(float);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCActionInterval {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};

class CCNode : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c)
    virtual void setRotation(float);                         // vptr +0x34
    CELL(0,e) CELL(0,f)
    CELL(1,0) CELL(1,1)
    virtual const CCPoint& getPosition();                     // +0x48
    virtual void setPosition(const CCPoint&);                 // +0x4c
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c) CELL(1,d) CELL(1,e) CELL(1,f)
    ROW(2)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4) CELL(3,5)
    CELL(3,6) CELL(3,7) CELL(3,8) CELL(3,9) CELL(3,a) CELL(3,b)
    virtual void addChild(CCNode*,int);                       // +0xf0
    CELL(3,d) CELL(3,e) CELL(3,f)
    CCAction* runAction(CCAction*);
    void stopActionByTag(int);
};
class CCLayer : public CCNode {};
class CCSprite : public CCNode {
public:
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a)
    virtual void setOpacity(unsigned char);                   // +0x12c
    virtual const ccColor3B& getColor();                      // +0x130
    CELL(4,d) CELL(4,e) CELL(4,f)
};
class CCParticleSystem : public CCNode {
public:
    ROW(4) ROW(5) ROW(6) ROW(7)
    CELL(8,0) CELL(8,1) CELL(8,2) CELL(8,3)
    virtual void setStartColor(const _ccColor4F&);             // +0x210
    CELL(8,5) CELL(8,6) CELL(8,7) CELL(8,8) CELL(8,9) CELL(8,a)
    CELL(8,b) CELL(8,c) CELL(8,d) CELL(8,e) CELL(8,f)
    CELL(9,0) CELL(9,1) CELL(9,2) CELL(9,3) CELL(9,4) CELL(9,5) CELL(9,6)
    CELL(9,7) CELL(9,8) CELL(9,9) CELL(9,a) CELL(9,b) CELL(9,c) CELL(9,d)
    virtual void setPositionType(tCCPositionType);            // +0x278
    CELL(9,f)
    virtual void setAutoRemoveOnFinish(bool);                 // +0x280
    void stopSystem();
    void resetSystem();
};
class CCParticleSystemQuad : public CCParticleSystem {
public:
    static CCParticleSystemQuad* create(const char*);
};
}

namespace CocosDenshion {
class SimpleAudioEngine {
public:
    static SimpleAudioEngine* sharedEngine();
    void stopBackgroundMusic(bool);
};
}

class GameSoundManager {
public:
    static GameSoundManager* sharedManager();
    void playEffect(const char*,float,float,float);
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;                  // +0x138
    static GameManager* sharedState();
    void reportPercentageForLevel(int,int,bool);
};
class GJGameLevel {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9)
    virtual int getLevelID() const;                          // +0x128
    CELL(4,b) CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f)
    ROW(5) ROW(6)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4) CELL(7,5) CELL(7,6)
    CELL(7,7) CELL(7,8) CELL(7,9)
    virtual GJLevelType getLevelType() const;                 // +0x1e8
    void savePercentage(int,bool);
};
class CCCircleWave : public cocos2d::CCNode {
public:
    ROW(4)
    CELL(5,0)
    virtual void setColor(cocos2d::ccColor3B);                 // +0x144
    CELL(5,2)
    virtual void setPosition(cocos2d::CCPoint);                // +0x14c
    static CCCircleWave* create(float,float,float,bool);
};
class GameObject : public cocos2d::CCSprite {};

class PlayerObject : public GameObject {
    unsigned char unknown004[0x350-4];
    bool resetting;
    unsigned char unknown351[0x355 - 0x351];
    bool inputTransition;
    unsigned char unknown356[6];
    float checkpointTimer;
    unsigned char unknown360[8];
    double verticalVelocity;
    unsigned char unknown370[0x384 - 0x370];
    int collisionState;
    unsigned char unknown388[0x3b4 - 0x388];
    cocos2d::CCParticleSystemQuad* groundParticles;
    cocos2d::CCParticleSystemQuad* trailingParticles;
    cocos2d::CCParticleSystemQuad* shipParticles;
    unsigned char unknown3c0[0x3ce - 0x3c0];
    bool dead;
    unsigned char unknown3cf[0x410 - 0x3cf];
    cocos2d::CCLayer* effectsLayer;
    unsigned char unknown414[1];
    bool locked;
    unsigned char unknown416[2];
    cocos2d::CCPoint animationPosition;
    unsigned char unknown438[4];
    GameObject* portalObject;
public:
    ROW(5) ROW(6) ROW(7) ROW(8) ROW(9) ROW(a)
    CELL(b,0) CELL(b,1)
    virtual bool getIsLocked() const;                         // +0x2c8
    CELL(b,3) CELL(b,4) CELL(b,5) CELL(b,6) CELL(b,7)
    virtual bool getHasJumped() const;                        // +0x2e0
    virtual bool getHasRingJumped() const;                    // +0x2e4
    void playerDestroyed();
    void resetObject();
    void stopRotation();
    void deactivateParticle();
    void touchedObject(GameObject*);
    void toggleGhostEffect(GhostType);
    void deactivateStreak();
    void removePendingCheckpoint();
    void flipGravity(bool);
    void toggleFlyMode(bool);
    void spawnCircle();
    void resetStreak();
};
class PlayLayer : public cocos2d::CCLayer {
    unsigned char unknown004[0x1b4-4];
    bool deathInProgress;
    unsigned char unknown1b5[0x1cc - 0x1b5];
    float endPortalX;
    unsigned char unknown1d0[0x1e1 - 0x1d0];
    bool hintsSuppressed;
    unsigned char unknown1e2[0x1ec - 0x1e2];
    PlayerObject* player;
    GJGameLevel* level;
    unsigned char unknown1f4[0x214 - 0x1f4];
    bool hasStartMarker;
    bool practiceMode;
    unsigned char unknown216[0x248 - 0x216];
    int attempts;
public:
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5) CELL(5,6) CELL(5,7)
    CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b) CELL(5,c) CELL(5,d) CELL(5,e)
    virtual bool getCleanReset() const;                       // +0x17c
    CELL(6,0)
    virtual cocos2d::CCPoint getStartPos() const;              // +0x184
    void destroyPlayer();
    void showHint();
    void resetLevel();
    void removeLastCheckpoint();
};
#endif
