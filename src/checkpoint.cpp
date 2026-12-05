#include "checkpoint.h"
using namespace cocos2d;

CheckpointObject::~CheckpointObject() {
    if (marker) marker->release();
}

CheckpointObject* CheckpointObject::create() {
    CheckpointObject* result=new CheckpointObject();
    if (result && result->init()) {
        result->autorelease();
    } else if (result) {
        delete result;
        result=0;
    }
    return result;
}

bool CheckpointObject::init() { return true; }

void CheckpointObject::setObject(GameObject* object) {
    if (marker != object) {
        if (object) object->retain();
        if (marker) marker->release();
        marker=object;
    }
}
GameObject* CheckpointObject::getObject() { return marker; }

CCPoint CheckpointObject::getPlayerPos() const { return playerPosition; }
void CheckpointObject::setPlayerPos(CCPoint point) { playerPosition=point; }
float CheckpointObject::getPlayerYVel() const { return playerYVelocity; }
void CheckpointObject::setPlayerYVel(float speed) { playerYVelocity=speed; }
bool CheckpointObject::getFlipGravity() const { return flipped; }
void CheckpointObject::setFlipGravity(bool flip) { flipped=flip; }
bool CheckpointObject::getFlyMode() const { return flying; }
void CheckpointObject::setFlyMode(bool fly) { flying=fly; }
bool CheckpointObject::getCanJump() const { return canJump; }
void CheckpointObject::setCanJump(bool enabled) { canJump=enabled; }
int CheckpointObject::getGhostType() const { return ghostType; }
void CheckpointObject::setGhostType(int value) { ghostType=value; }
CCPoint CheckpointObject::getCameraPos() const { return cameraPosition; }
void CheckpointObject::setCameraPos(CCPoint point) { cameraPosition=point; }
ccColor3B CheckpointObject::getBGColor() const { return backgroundColor; }
void CheckpointObject::setBGColor(ccColor3B color) { backgroundColor=color; }
ccColor3B CheckpointObject::getGroundColor() const { return groundColor; }
void CheckpointObject::setGroundColor(ccColor3B color) { groundColor=color; }
EnterEffect CheckpointObject::getActiveEnterEffect() const { return enterEffect; }
void CheckpointObject::setActiveEnterEffect(EnterEffect effect) { enterEffect=effect; }
GameObject* CheckpointObject::getPortalObject() const { return portal; }
void CheckpointObject::setPortalObject(GameObject* object) { portal=object; }

void PlayerObject::saveToCheckpoint(CheckpointObject* checkpoint) {
    checkpoint->setPlayerPos(getPosition());
    checkpoint->setPlayerYVel(static_cast<float>(verticalSpeed));
    checkpoint->setFlipGravity(flipped);
    checkpoint->setFlyMode(flying);
    checkpoint->setCanJump(canJump);
    checkpoint->setGhostType(ghostType);
    if (flying && portal) checkpoint->setPortalObject(portal);
}

static const char markerFrame[] __attribute__((section(".gd_checkpoint_marker"))) = "checkpoint_01_001.png";

CheckpointObject* PlayLayer::createCheckpoint() {
    CheckpointObject* checkpoint=CheckpointObject::create();
    player->saveToCheckpoint(checkpoint);
    checkpoint->setBGColor(activeBGColor);
    checkpoint->setGroundColor(activeGroundColor);
    checkpoint->setActiveEnterEffect(activeEnterEffect);
    checkpoint->setCameraPos(GameManager::sharedState()->getPlayLayer()->getCameraPos());
    GameObject* marker=GameObject::create(markerFrame);
    marker->setObjectParent(batch);
    marker->setObjectKey(44);
    marker->customSetup();
    marker->setStartPos(player->getPosition());
    checkpoint->setObject(marker);
    return checkpoint;
}
