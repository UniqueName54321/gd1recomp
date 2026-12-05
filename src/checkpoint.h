#ifndef GD10_CHECKPOINT_ABI_H
#define GD10_CHECKPOINT_ABI_H
#include "vslots.h"

// Isolated views of the 1.0 ARM layouts, not complete engine declarations.
namespace cocos2d {
class CCPoint {
    unsigned char state[32];
public:
    CCPoint();
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
struct _ccColor3B { unsigned char r,g,b; };
typedef _ccColor3B ccColor3B;
class CCObject {
public:
    void retain();
    void release();
    CCObject* autorelease();
};
class CCNode : public CCObject {
    unsigned char nodeState[0x128-4];
public:
    CCNode();
    virtual void reservedCopySlot();
    virtual ~CCNode();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c)
    CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8) CELL(4,9)
};
}
enum EnterEffect { EnterEffect_AbiMin=-1, EnterEffect_AbiMax=0x7fffffff };
class GameObject;
class CheckpointObject : public cocos2d::CCNode {
    GameObject* marker;               // 0x128
    cocos2d::CCPoint playerPosition;   // 0x12c
    float playerYVelocity;            // 0x14c
    bool flipped, flying, canJump;
    unsigned char _153;
    int ghostType;
    cocos2d::CCPoint cameraPosition;   // 0x158
    cocos2d::ccColor3B backgroundColor,groundColor;
    unsigned char _17e[2];
    EnterEffect enterEffect;
    GameObject* portal;
public:
    virtual ~CheckpointObject();
    virtual cocos2d::CCPoint getPlayerPos() const;
    virtual void setPlayerPos(cocos2d::CCPoint);
    virtual float getPlayerYVel() const;
    virtual void setPlayerYVel(float);
    virtual bool getFlipGravity() const;
    virtual void setFlipGravity(bool);
    virtual bool getFlyMode() const;
    virtual void setFlyMode(bool);
    virtual bool getCanJump() const;
    virtual void setCanJump(bool);
    virtual int getGhostType() const;
    virtual void setGhostType(int);
    virtual cocos2d::CCPoint getCameraPos() const;
    virtual void setCameraPos(cocos2d::CCPoint);
    virtual cocos2d::ccColor3B getBGColor() const;
    virtual void setBGColor(cocos2d::ccColor3B);
    virtual cocos2d::ccColor3B getGroundColor() const;
    virtual void setGroundColor(cocos2d::ccColor3B);
    virtual EnterEffect getActiveEnterEffect() const;
    virtual void setActiveEnterEffect(EnterEffect);
    virtual GameObject* getPortalObject() const;
    virtual void setPortalObject(GameObject*);
    static CheckpointObject* create();
    bool init();
    void setObject(GameObject*);
    GameObject* getObject();
};
typedef char CheckpointSizeCheck[(sizeof(CheckpointObject)==0x188)?1:-1];

class GameObject : public cocos2d::CCObject {
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    ROW(6)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4)
    virtual void setStartPos(cocos2d::CCPoint);
    CELL(7,6) CELL(7,7) CELL(7,8) CELL(7,9) CELL(7,a)
    CELL(7,b) CELL(7,c) CELL(7,d) CELL(7,e) CELL(7,f)
    ROW(8)
    CELL(9,0) CELL(9,1) CELL(9,2) CELL(9,3) CELL(9,4)
    CELL(9,5) CELL(9,6) CELL(9,7) CELL(9,8) CELL(9,9)
    CELL(9,a) CELL(9,b) CELL(9,c)
    virtual void setObjectKey(int);
    CELL(9,e) CELL(9,f) CELL(a,0) CELL(a,1) CELL(a,2)
    CELL(a,3) CELL(a,4) CELL(a,5)
    virtual void setObjectParent(cocos2d::CCNode*);
    static GameObject* create(const char*);
    void customSetup();
};
class PlayerObject {
    unsigned char _004[0x31c-4];
    int ghostType;
    unsigned char _320[0x352-0x320];
    bool canJump;
    unsigned char _353[0x368-0x353];
    double verticalSpeed;
    unsigned char _370[0x3cc-0x370];
    bool flying, flipped;
    unsigned char _3ce[0x43c-0x3ce];
    GameObject* portal;
public:
    ROW(0)
    CELL(1,0) CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    void saveToCheckpoint(CheckpointObject*);
};
class PlayLayer {
    unsigned char _004[0x154-4];
    EnterEffect activeEnterEffect;
    unsigned char _158[0x1c8-0x158];
    cocos2d::ccColor3B activeGroundColor;
    unsigned char _1cb[0x1ec-0x1cb];
    PlayerObject* player;
    unsigned char _1f0[0x218-0x1f0];
    cocos2d::CCNode* batch;
    unsigned char _21c[8];
    cocos2d::ccColor3B activeBGColor;
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4)
    CELL(5,5) CELL(5,6) CELL(5,7)
    virtual cocos2d::CCPoint getCameraPos() const;
    CheckpointObject* createCheckpoint();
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
