#include "object_special.h"
using namespace cocos2d;

RingObject::~RingObject() {}

RingObject* RingObject::create(const char* frame) {
    RingObject* ring=new RingObject();
    if (ring && ring->init(frame)) ring->autorelease();
    else if (ring) { delete ring; ring=0; }
    return ring;
}

bool RingObject::init(const char* frame) {
    if (!GameObject::init(frame)) return false;
    CCSize window=CCDirector::sharedDirector()->getWinSize();
    return this;
}

void RingObject::updateColors(_ccColor3B) {}

void RingObject::setPosition(const CCPoint& point) {
    GameObject::setPosition(point);
}

void RingObject::setVisible(bool visible) {
    GameObject::setVisible(visible);
}

void RingObject::triggerActivated() {
    triggerConsumed=true;
    powerOffObject();
}

void RingObject::powerOnObject() {
    stateVar=true;
    if (pulseScheduled) return;
    pulseScheduled=true;
    for (int i=0;i<2;++i) {
        runAction(CCSequence::create(CCDelayTime::create(i*0.06f),
            CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&RingObject::spawnCircle)),0));
    }
}

void RingObject::powerOffObject() {
    if (!pulseScheduled) return;
    pulseScheduled=false;
}

void RingObject::spawnCircle() {
    CCCircleWave* wave=CCCircleWave::create(5.0f,55.0f,0.25f,false);
    wave->setPosition(getPosition());
    GameManager::sharedState()->getPlayLayer()->getGameLayer()->addChild(reinterpret_cast<CCNode*>(wave),0);
    wave->setCircleMode(RingCircleMode);
}

void RingObject::setScale(float scale) {
    GameObject::setScale(scale+0.3f < 1.2f ? scale+0.3f : 1.2f);
}
