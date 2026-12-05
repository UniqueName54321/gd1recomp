// Partial ARM ABI view of the circle effect invoked by the ring.
#include "vslots.h"
namespace cocos2d {
class __attribute__((aligned(4))) CCPoint {
    unsigned char data[32];
public:
    CCPoint();
    ~CCPoint();
};
class CCObject {
public:
    CCObject* autorelease();
    void release();
};
class CCAction {};
class CCFiniteTimeAction : public CCAction {};
class CCActionInterval : public CCFiniteTimeAction {};
class CCActionTween : public CCActionInterval {
public:
    static CCActionTween* create(float,const char*,float,float);
};
class CCEaseOut : public CCActionInterval {
public:
    static CCEaseOut* create(CCActionInterval*,float);
};
class CCCallFunc : public CCFiniteTimeAction {
public:
    static CCCallFunc* create(CCObject*,void (CCObject::*)());
};
class CCSpawn : public CCActionInterval {
public:
    static CCSpawn* create(CCFiniteTimeAction*,...);
};
class CCSequence : public CCActionInterval {
public:
    static CCSequence* create(CCFiniteTimeAction*,...);
};
class CCNode : public CCObject {
    unsigned char state[0x128-4];
public:
    CCNode();
    CELL(0,0)
    virtual ~CCNode();
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4)
    CELL(4,5) CELL(4,6) CELL(4,7) CELL(4,8)
    void removeMeAndCleanup();
};
class CCActionManager {
public:
    void addAction(CCAction*,CCNode*,bool);
};
class CCDirector {
public:
    static CCDirector* sharedDirector();
    ROW(0)
    virtual CCActionManager* getActionManager();
};
}

using namespace cocos2d;
class CCCircleWave : public CCNode {
    CCNode* follow;
    float width,radius,opacity;
    unsigned char r,g,b;
    CCPoint position;
    int mode,lineWidth;
    float opacityMod;
public:
    virtual ~CCCircleWave();
    static CCCircleWave* create(float,float,float,bool);
    bool init(float,float,float,bool);
    void baseSetup(float);
    CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d) CELL(4,e) CELL(4,f)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5)
    CELL(5,6) CELL(5,7) CELL(5,8) CELL(5,9)
};
CCCircleWave::~CCCircleWave() { if (follow) follow->release(); }
CCCircleWave* CCCircleWave::create(float start,float end,float time,bool flicker) {
    CCCircleWave* wave=new CCCircleWave();
    if (wave && wave->init(start,end,time,flicker)) {
        wave->autorelease();
        return wave;
    }
    if (wave) { delete wave; wave=0; }
    return 0;
}
static const char radiusKey[] __attribute__((section(".gd_circle_radius")))="radius";
static const char opacityKey[] __attribute__((section(".gd_circle_opacity")))="opacity";
bool CCCircleWave::init(float start,float end,float time,bool flicker) {
    baseSetup(start);
    if (!flicker) {
        CCActionInterval* expand=CCActionTween::create(time,radiusKey,radius,end);
        expand=CCEaseOut::create(expand,2.0f);
        CCActionInterval* fade=CCActionTween::create(time,opacityKey,opacity,0.0f);
        fade=CCEaseOut::create(fade,2.0f);
        CCSpawn* both=CCSpawn::create(expand,fade,0);
        CCCallFunc* removal=CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&CCNode::removeMeAndCleanup));
        CCSequence* finish=CCSequence::create(both,removal,0);
        CCDirector::sharedDirector()->getActionManager()->addAction(finish,this,false);
    } else {
        opacity=0.0f;
        CCActionTween* expand=CCActionTween::create(time,radiusKey,radius,end);
        CCActionTween* brighten=CCActionTween::create(time*0.5f,opacityKey,opacity,255.0f);
        CCActionTween* fade=CCActionTween::create(time*0.5f,opacityKey,255.0f,0.0f);
        CCCallFunc* removal=CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&CCNode::removeMeAndCleanup));
        CCSequence* fadeAndRemove=CCSequence::create(brighten,fade,removal,0);
        CCSpawn* both=CCSpawn::create(expand,fadeAndRemove,0);
        CCDirector::sharedDirector()->getActionManager()->addAction(both,this,false);
    }
    return true;
}
void CCCircleWave::baseSetup(float start) {
    radius=start;
    opacity=255.0f;
    opacityMod=1.0f;
    r=255;
    g=255;
    b=255;
    mode=0;
    lineWidth=2;
    follow=0;
}
