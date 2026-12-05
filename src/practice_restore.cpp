#include "vslots.h"

// Partial ARM ABI views used only for the practice restoration slice.
namespace cocos2d {
class CCPoint {
    unsigned char prefix[24];
public:
    float x,y;
    ~CCPoint();
    CCPoint& operator=(const CCPoint&);
};
class CCObject;
class CCArray {
public:
    unsigned count();
    CCObject* lastObject();
};
struct _ccColor3B { unsigned char r,g,b; };
}
enum EnterEffect { enterEffectZero };
enum GhostType { ghostTypeZero };
class GameObject {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2)
    virtual void setPosition(const cocos2d::CCPoint&);
};

class CheckpointObject {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
    virtual cocos2d::CCPoint getPlayerPos() const;
    CELL(4,b)
    virtual float getPlayerYVel() const;
    CELL(4,d)
    virtual bool getFlipGravity() const;
    CELL(4,f)
    virtual bool getFlyMode() const;
    CELL(5,1)
    virtual bool getCanJump() const;
    CELL(5,3)
    virtual int getGhostType() const;
    CELL(5,5)
    virtual cocos2d::CCPoint getCameraPos() const;
    CELL(5,7)
    virtual cocos2d::_ccColor3B getBGColor() const;
    CELL(5,9)
    virtual cocos2d::_ccColor3B getGroundColor() const;
    CELL(5,b)
    virtual EnterEffect getActiveEnterEffect() const;
    CELL(5,d)
    virtual GameObject* getPortalObject() const;
};

class PlayerObject {
    unsigned char prefix[0x352-4];
    bool canJump;
    unsigned char beforeYVelocity[0x368-0x353];
    double yVelocity;
    unsigned char beforeFly[0x3cc-0x370];
    bool flyMode;
public:
    virtual void playerSlot0();
    void loadFromCheckpoint(CheckpointObject*);
    void flipGravity(bool);
    void toggleFlyMode(bool);
    void toggleGhostEffect(GhostType);
    void resetStreak();
};

class PlayLayer {
    unsigned char prefix[0x150];
    cocos2d::CCArray* checkpoints;
    unsigned char beforePlayer[0x1ec-0x154];
    PlayerObject* player;
    unsigned char beforeCamera[0x1f4-0x1f0];
    cocos2d::CCPoint cameraPosition;
public:
    void loadLastCheckpoint();
    void tintBackground(cocos2d::_ccColor3B,float);
    void tintGround(cocos2d::_ccColor3B,float);
    void setActiveEnterEffect(EnterEffect);
    void switchToFlyMode(GameObject*,bool);
};

class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
    CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};

void PlayerObject::loadFromCheckpoint(CheckpointObject* checkpoint) {
    reinterpret_cast<GameObject*>(this)->setPosition(checkpoint->getPlayerPos());
    yVelocity=checkpoint->getPlayerYVel();
    flipGravity(checkpoint->getFlipGravity());
    toggleFlyMode(checkpoint->getFlyMode());
    canJump=checkpoint->getCanJump();
    toggleGhostEffect(static_cast<GhostType>(checkpoint->getGhostType()));
    if (flyMode && checkpoint->getPortalObject())
        GameManager::sharedState()->getPlayLayer()->switchToFlyMode(checkpoint->getPortalObject(),true);
    resetStreak();
}

void PlayLayer::loadLastCheckpoint() {
    if (!checkpoints->count()) return;
    CheckpointObject* checkpoint=reinterpret_cast<CheckpointObject*>(checkpoints->lastObject());
    cameraPosition=checkpoint->getCameraPos();
    player->loadFromCheckpoint(checkpoint);
    tintBackground(checkpoint->getBGColor(),0.0f);
    tintGround(checkpoint->getGroundColor(),0.0f);
    setActiveEnterEffect(checkpoint->getActiveEnterEffect());
}
