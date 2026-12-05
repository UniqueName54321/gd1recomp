#ifndef GD10_OBJECT_SPECIAL_H
#define GD10_OBJECT_SPECIAL_H
#include "vslots.h"

// Isolated ARM 1.0 ABI views for ring creation and presentation.
namespace cocos2d {
struct _ccColor3B { unsigned char r,g,b; };
class CCPoint {
    unsigned char state[32];
public:
    CCPoint(const CCPoint&);
    ~CCPoint();
};
class CCSize {
    unsigned char state[32];
public:
    ~CCSize();
};
class CCNode;
class CCObject { public: CCObject* autorelease(); };
class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCDelayTime : public CCFiniteTimeAction { public: static CCDelayTime* create(float); };
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSequence : public CCFiniteTimeAction {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    CCSize getWinSize();
};
class CCNode : public CCObject {
    unsigned char state[0x128-4];
public:
    CELL(0,0)
    virtual ~CCNode();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7) CELL(0,8)
    CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e)
    CELL(0,f) CELL(1,0) CELL(1,1)
    virtual const CCPoint& getPosition();
    virtual void setPosition(const CCPoint&);
    CELL(1,4) CELL(1,5) CELL(1,6) CELL(1,7) CELL(1,8) CELL(1,9)
    CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
    CELL(1,e) CELL(1,f) ROW(2) CELL(3,0) CELL(3,1) CELL(3,2)
    CELL(3,3) CELL(3,4) CELL(3,5) CELL(3,6) CELL(3,7) CELL(3,8)
    CELL(3,9) CELL(3,a) CELL(3,b)
    virtual void addChild(CCNode*,int);
    CELL(3,d) CELL(3,e) CELL(3,f) ROW(4) CELL(5,0) CELL(5,1)
    CELL(5,2) CELL(5,3)
    CCAction* runAction(CCAction*);
};
}
namespace ring_abi {
class SpritePrimary : public cocos2d::CCNode {
public:
    virtual void setScale(float);
    CELL(5,5) CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a)
    CELL(5,b) CELL(5,c) CELL(5,d) CELL(5,e) CELL(5,f) ROW(6)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4) CELL(7,5)
    CELL(7,6) CELL(7,7) CELL(7,8) CELL(7,9)
    virtual void triggerActivated();
    virtual void powerOnObject();
    virtual void powerOffObject();
    CELL(7,d) CELL(7,e) CELL(7,f) ROW(8) ROW(9) CELL(a,0)
    CELL(a,1) CELL(a,2) CELL(a,3) CELL(a,4) CELL(a,5) CELL(a,6)
};
class SpriteBlend { public: CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) };
class SpriteColor { public: CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) };
}
class GameObject : public ring_abi::SpritePrimary, public ring_abi::SpriteBlend,
                   public ring_abi::SpriteColor {
    unsigned char prePulse[0x272-0x130];
protected:
    bool pulseScheduled;
    unsigned char preFlags[0x30d-0x273];
    bool triggerConsumed;
    bool stateVar; // GameObject::getStateVar, set true by ring power-on
    unsigned char remainder[0x318-0x30f];
public:
    GameObject();
    virtual ~GameObject();
    bool init(const char*);
    virtual void setPosition(const cocos2d::CCPoint&);
    virtual void setVisible(bool);
    virtual void setScale(float);
};

class RingObject : public GameObject {
public:
    virtual ~RingObject();
    static RingObject* create(const char*);
    bool init(const char*);
    void updateColors(cocos2d::_ccColor3B);
    void setPosition(const cocos2d::CCPoint&);
    void setVisible(bool);
    void triggerActivated();
    void powerOnObject();
    void powerOffObject();
    void spawnCircle();
    void setScale(float);
};
enum CircleMode { RingCircleMode=1 };
class CCCircleWave {
public:
    static CCCircleWave* create(float,float,float,bool);
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2)
    virtual void setPosition(cocos2d::CCPoint);
    CELL(5,4)
    virtual void setCircleMode(CircleMode);
};
class PlayLayer {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) CELL(5,0)
    CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5) CELL(5,6)
    CELL(5,7) CELL(5,8) CELL(5,9) CELL(5,a) CELL(5,b) CELL(5,c)
    virtual cocos2d::CCNode* getGameLayer() const;
};
class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) CELL(4,0) CELL(4,1)
    CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6) CELL(4,7)
    CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};
#endif
