// Isolated layout declarations for compiler-generated constructor/destructor
// entry points. Virtual slots are shape information, not engine methods.
#include "vslots.h"

namespace cocos2d {
class CCObject {
public:
    void release();
};
class CCPoint {
    unsigned char state[32];
public:
    CCPoint();
    ~CCPoint();
};
}

namespace lifecycle_abi {
class LayerPrimary {
    unsigned char state[0x128-4];
public:
    virtual ~LayerPrimary();
    CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3) ROW(4) ROW(5)
    CELL(6,0) CELL(6,1) CELL(6,2) CELL(6,3) CELL(6,4) CELL(6,5) CELL(6,6)
};

class LayerTouch {
public:
    virtual ~LayerTouch();
    CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
    CELL(0,6) CELL(0,7) CELL(0,8) CELL(0,9)
};
class LayerAccelerometer {
public:
    CELL(0,0)
};
class LayerKeypad {
public:
    CELL(0,0) CELL(0,1)
};

class PlayerPrimary {
    unsigned char state[0x128-4];
public:
    virtual ~PlayerPrimary();
    CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3) ROW(4) ROW(5) ROW(6) ROW(7) ROW(8) ROW(9) ROW(a)
    CELL(b,0) CELL(b,1) CELL(b,2) CELL(b,3) CELL(b,4)
    CELL(b,5) CELL(b,6) CELL(b,7) CELL(b,8) CELL(b,9)
};
class PlayerColor {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3)
};
class PlayerTexture {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
};
}

namespace cocos2d {
class CCLayer : public lifecycle_abi::LayerPrimary,
                public lifecycle_abi::LayerTouch,
                public lifecycle_abi::LayerAccelerometer,
                public lifecycle_abi::LayerKeypad {
    unsigned char state[0x148-0x134];
public:
    CCLayer();
    virtual ~CCLayer();
};
}

class GameObject : public lifecycle_abi::PlayerPrimary,
                   public lifecycle_abi::PlayerColor, public lifecycle_abi::PlayerTexture {
    unsigned char state[0x318-0x130];
public:
    GameObject();
    virtual ~GameObject();
};
class PlayLayer;
class GameManager {
public:
    static GameManager* sharedState();
    ROW(0) ROW(1) ROW(2) ROW(3) CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3)
    CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b)
    CELL(4,c) CELL(4,d) CELL(4,e)
    virtual void setPlayLayer(PlayLayer*);
};
class PlayLayer : public cocos2d::CCLayer {
    cocos2d::CCObject* levelSettings;           // +0x148
    unsigned char gap14c[4];
    cocos2d::CCObject* checkpoints;             // +0x150
    unsigned char gap154[0x188-0x154];
    cocos2d::CCObject* sections;                // +0x188
    cocos2d::CCObject* hazards;
    cocos2d::CCObject* activeObjects;
    cocos2d::CCObject* spawnTriggers;
    cocos2d::CCObject* optionalObjects;
    cocos2d::CCObject* allLevelObjects;
    cocos2d::CCObject* stateObjects;            // +0x1a0
    unsigned char gap1a4[0x1e4-0x1a4];
    cocos2d::CCObject* effects;
    unsigned char gap1e8[8];
    cocos2d::CCObject* level;                  // +0x1f0
    cocos2d::CCPoint cameraPosition;           // +0x1f4, object lifetime only
    unsigned char gap214[0x228-0x214];
    cocos2d::CCPoint startMarker;              // +0x228
    unsigned char gap248[0x254-0x248];
public:
    PlayLayer();
    virtual ~PlayLayer();
};
class PlayerObject : public GameObject {
    unsigned char gap318[0x390-0x318];
    cocos2d::CCPoint point390;
    unsigned char gap3b0[0x3d0-0x3b0];
    cocos2d::CCPoint point3d0;
    cocos2d::CCPoint point3f0;
    unsigned char gap410[8];
    cocos2d::CCPoint point418;
public:
    PlayerObject();
    virtual ~PlayerObject();
};

PlayLayer::PlayLayer() {}
PlayLayer::~PlayLayer() {
    if (effects) effects->release();
    if (sections) sections->release();
    if (level) level->release();
    if (hazards) hazards->release();
    if (activeObjects) activeObjects->release();
    if (allLevelObjects) allLevelObjects->release();
    if (optionalObjects) optionalObjects->release();
    if (spawnTriggers) spawnTriggers->release();
    if (checkpoints) checkpoints->release();
    if (stateObjects) stateObjects->release();
    if (levelSettings) levelSettings->release();
    GameManager::sharedState()->setPlayLayer(0);
}

PlayerObject::PlayerObject() {}
PlayerObject::~PlayerObject() {}
