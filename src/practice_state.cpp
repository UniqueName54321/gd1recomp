#include "practice_state.h"

extern "C" float gd10_clock_seconds();

void PlayerObject::tryPlaceCheckpoint() {
    if (!GameManager::sharedState()->getPlayLayer() ||
        !GameManager::sharedState()->getPlayLayer()->getPracticeMode() ||
        !GameManager::sharedState()->getAutoCheckpoints())
        return;

    if (flyMode) {
        if (!pendingCheckpoint) {
            CheckpointObject* last=GameManager::sharedState()->getPlayLayer()->getLastCheckpoint();
            if (!last || getPosition().x-last->getObject()->getStartPos().x>600.0f) {
                pendingCheckpoint=GameManager::sharedState()->getPlayLayer()->createCheckpoint();
                pendingCheckpoint->retain();
            }
        }
        if (!pendingCheckpoint)
            return;
        if (getPosition().x-pendingCheckpoint->getObject()->getStartPos().x>600.0f) {
            GameManager::sharedState()->getPlayLayer()->storeCheckpoint(pendingCheckpoint);
            removePendingCheckpoint();
        } else {
            return;
        }
    } else if (checkpointLanding) {
        checkpointLanding=false;
        CheckpointObject* last=GameManager::sharedState()->getPlayLayer()->getLastCheckpoint();
        if (!last || getPosition().x-last->getObject()->getStartPos().x>600.0f) {
            temporaryMotion=1.0f;
            temporaryMotionStart=gd10_clock_seconds();
            GameManager::sharedState()->getPlayLayer()->markCheckpoint();
        }
    }
}

void PlayerObject::removePendingCheckpoint() {
    if (!pendingCheckpoint)
        return;
    GameObject* object=pendingCheckpoint->getObject();
    GameManager::sharedState()->getPlayLayer()->removeObjectFromSection(object);
    object->removeGlow();
    reinterpret_cast<cocos2d::CCNode*>(object)->removeMeAndCleanup();
    pendingCheckpoint->release();
    pendingCheckpoint=0;
}

void GameManager::setAutoCheckpoints(bool enabled) {
    autoCheckpoints=enabled;
}

void GameObject::setStateVar(bool value) {
    stateVar=value;
}

cocos2d::CCPoint PlayerObject::getPortalP() const {
    return portalPosition;
}

void PlayerObject::setPortalP(cocos2d::CCPoint position) {
    portalPosition=position;
}
