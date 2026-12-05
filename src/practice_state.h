#ifndef GD10_PRACTICE_STATE_H
#define GD10_PRACTICE_STATE_H
#include "vslots.h"

// Independently linked Android ARM ABI views for practice placement and state.
namespace cocos2d {
class CCPoint {
    unsigned char _base[24];
public:
    float x,y;
    CCPoint(const CCPoint&);
    CCPoint& operator=(const CCPoint&);
    ~CCPoint();
};
class CCObject {
public:
    void retain();
    void release();
};
class CCNode {
public:
    void removeMeAndCleanup();
};
}
class GameObject {
    unsigned char _base[0x30e - 4];
    bool stateVar;
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    ROW(4)
    ROW(5)
    ROW(6)
    ROW(7)
    CELL(8,0)
    CELL(8,1)
    CELL(8,2)
    CELL(8,3)
    CELL(8,4)
    CELL(8,5)
    CELL(8,6)
    virtual cocos2d::CCPoint getStartPos() const;
    void removeGlow();
    void setStateVar(bool);
};
class CheckpointObject : public cocos2d::CCObject {
public:
    GameObject* getObject();
};
class PlayLayer {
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
    CELL(5,4)
    CELL(5,5)
    CELL(5,6)
    CELL(5,7)
    CELL(5,8)
    CELL(5,9)
    virtual bool getPracticeMode() const;
    CheckpointObject* getLastCheckpoint();
    CheckpointObject* createCheckpoint();
    void markCheckpoint();
    void storeCheckpoint(CheckpointObject*);
    void removeObjectFromSection(GameObject*);
};
class GameManager {
    unsigned char _base[0x188-4];
    bool autoCheckpoints;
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
    virtual PlayLayer* getPlayLayer() const;
    CELL(4,f)
    ROW(5)
    ROW(6)
    CELL(7,0)
    CELL(7,1)
    virtual bool getAutoCheckpoints() const;
    static GameManager* sharedState();
    void setAutoCheckpoints(bool);
};
class PlayerObject {
    unsigned char _base[0x355-4];
    bool checkpointLanding;
    unsigned char _356[0x35c-0x356];
    float temporaryMotion, temporaryMotionStart;
    unsigned char _364[0x388-0x364];
    CheckpointObject* pendingCheckpoint;
    unsigned char _38c[0x3cc-0x38c];
    bool flyMode;
    unsigned char _3cd[0x3f0-0x3cd];
    cocos2d::CCPoint portalPosition;
public:
    ROW(0)
    CELL(1,0)
    CELL(1,1)
    virtual const cocos2d::CCPoint& getPosition();
    void tryPlaceCheckpoint();
    void removePendingCheckpoint();
    cocos2d::CCPoint getPortalP() const;
    void setPortalP(cocos2d::CCPoint);
};
#endif
