#include "ship_visual.h"

using namespace cocos2d;
extern "C" float floorf(float);
extern "C" ccColor3B gd10_color3(unsigned char,unsigned char,unsigned char);
extern "C" const CCPoint gd10_player_reset_point_zero __attribute__((visibility("hidden")));

void PlayLayer::switchToFlyMode(GameObject* portal, bool immediately) {
    player->setPortalP(portal->getPosition());
    player->setPortalObject(portal);
    player->toggleFlyMode(true);
    toggleGlitter(true);

    CCSize winSize = CCDirector::sharedDirector()->getWinSize();
    flightBottom = portal->getPosition().y - 160.0f + 10.0f;
    float tile = flightBottom / 30.0f;
    flightBottom = floorf(tile) * 30.0f;
    flightBottom = (flightBottom > 90.0f) ? flightBottom : 90.0f;
    flightTop = flightBottom + 320.0f - 20.0f;
    flightCenter = flightBottom + 160.0f - 10.0f;
    animateInGround(immediately);

    float y = flightCenter + winSize.height / -2.0f;
    if (!immediately) {
        cameraMoveY(y,0.5f,1.4f);
    } else {
        tweeningCameraY = true;
        cameraY = y;
    }
}

void PlayLayer::animateInGround(bool immediately) {
    if (groundEnabled) return;
    groundEnabled = true;
    lowerLayer->stopAllActions();
    upperLayer->stopAllActions();
    lowerLayer->setVisible(true);
    upperLayer->setVisible(true);
    if (!immediately) {
        CCActionInterval* lower = CCMoveTo::create(0.5f,CCPoint(0.0f,lowerMaskY));
        lower = CCEaseInOut::create(lower,2.0f);
        CCActionInterval* upper = CCMoveTo::create(0.5f,CCPoint(0.0f,upperMaskY));
        upper = CCEaseInOut::create(upper,2.0f);
        lowerLayer->runAction(lower);
        upperLayer->runAction(upper);
        lowerMask->setOpacity(0);
        upperMask->setOpacity(0);
        lowerLine->setOpacity(0);
        upperLine->setOpacity(0);
        lowerMask->runAction(CCFadeIn::create(0.5f));
        upperMask->runAction(CCFadeIn::create(0.5f));
        lowerLine->runAction(CCFadeIn::create(0.5f));
        upperLine->runAction(CCFadeIn::create(0.5f));
    } else {
        lowerLayer->setPosition(CCPoint(0.0f,lowerMaskY));
        upperLayer->setPosition(CCPoint(0.0f,upperMaskY));
        lowerMask->setOpacity(255);
        upperMask->setOpacity(255);
        lowerLine->setOpacity(255);
        upperLine->setOpacity(255);
    }
}

void PlayerObject::toggleFlyMode(bool enabled) {
    if (flying == enabled) return;

    stopRotation();
    flying = enabled;
    yVelocity *= 0.5;
    setRotation(0.0f);
    onGround = false;
    canJump = false;
    jumpVisual = false;
    removePendingCheckpoint();
    if (flying) {
        primaryIcon->setScale(0.55f);
        primaryIcon->setPosition(CCPoint(0.0f,5.0f));
        shipIcon->setVisible(true);
        shipIcon->setPosition(CCPoint(0.0f,-5.0f));
        shipExhaust->resetSystem();
        shipThrust->resetSystem();
        shipThrust->stopSystem();
        thrustParticleActive = false;
        deactivateParticle();
        spawnPortalCircle(gd10_color3(255,0,255),50.0f);
        activateStreak();
        if (gravityFlipped)
            setScaleY(-1.0f);
        else
            setScaleY(1.0f);
    } else {
        runRotateAction();
        primaryIcon->setScale(1.0f);
        primaryIcon->setPosition(gd10_player_reset_point_zero);
        shipIcon->setVisible(false);
        shipExhaust->stopSystem();
        shipThrust->stopSystem();
        trailParticle->stopSystem();
        if (!resetting)
            spawnPortalCircle(gd10_color3(0,255,100),50.0f);
        deactivateStreak();
        setScaleY(1.0f);
    }
}
