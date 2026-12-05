#include "player_death_abi.h"

using namespace cocos2d;
using CocosDenshion::SimpleAudioEngine;

extern "C" _ccColor4F gd10_death_color4(ccColor3B);
extern "C" const CCPoint gd10_player_reset_point_zero __attribute__((visibility("hidden")));

static const char explodeSound[] __attribute__((section(".gd_death_explode_sound"))) = "explode_11.ogg";
static const char explodeParticle[] __attribute__((section(".gd_death_explode_particle"))) = "explodeEffect.plist";

void PlayLayer::destroyPlayer() {
    if (player->getIsLocked()) return;
    if (deathInProgress) return;

    if (!hintsSuppressed && level->getLevelID() == 1 && !player->getHasJumped() && attempts > 1)
        showHint();
    if (!hintsSuppressed && level->getLevelID() == 3 && !player->getHasRingJumped() && attempts > 1)
        showHint();

    deathInProgress = true;
    player->playerDestroyed();
    if (!practiceMode)
        SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(false);
    GameSoundManager::sharedManager()->playEffect(explodeSound,1.0f,0.0f,0.65f);
    runAction(CCSequence::create(CCDelayTime::create(1.0f),
        CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayLayer::resetLevel)),0));

    if (!hasStartMarker) {
        const int percent = static_cast<int>(player->getPosition().x / endPortalX * 100.0f);
        level->savePercentage(percent,practiceMode);
        if (level->getLevelType() == ReportedLevel)
            GameManager::sharedState()->reportPercentageForLevel(level->getLevelID(),percent,practiceMode);
    }
}

void PlayerObject::playerDestroyed() {
    if (checkpointTimer != 0.0f) {
        GameManager::sharedState()->getPlayLayer()->removeLastCheckpoint();
        checkpointTimer = 0.0f;
    }
    dead = true;
    stopRotation();
    deactivateParticle();
    touchedObject(0);
    groundParticles->stopSystem();
    trailingParticles->stopSystem();
    shipParticles->stopSystem();
    toggleGhostEffect(NoGhost);
    CCFadeTo* fade = CCFadeTo::create(0.05f,0);
    fade->setTag(2);
    runAction(fade);

    CCParticleSystemQuad* explosion = CCParticleSystemQuad::create(explodeParticle);
    explosion->setPositionType(Grouped);
    effectsLayer->addChild(explosion,3);
    explosion->setAutoRemoveOnFinish(true);
    explosion->setPosition(getPosition());
    explosion->setStartColor(gd10_death_color4(getColor()));
    explosion->resetSystem();

    CCCircleWave* wave = CCCircleWave::create(10.0f,90.0f,0.5f,false);
    wave->setColor(getColor());
    wave->setPosition(getPosition());
    effectsLayer->addChild(wave,0);
}

void PlayerObject::resetObject() {
    resetting = true;
    deactivateStreak();
    removePendingCheckpoint();
    checkpointTimer = 0.0f;
    animationPosition = gd10_player_reset_point_zero;
    portalObject = 0;
    locked = false;
    collisionState = 0;
    inputTransition = false;
    setPosition(GameManager::sharedState()->getPlayLayer()->getStartPos());
    verticalVelocity = 0.0;
    flipGravity(false);
    toggleFlyMode(false);
    stopRotation();
    setRotation(0.0f);
    dead = false;
    stopActionByTag(2);
    setOpacity(255);
    toggleGhostEffect(NoGhost);

    if (GameManager::sharedState()->getPlayLayer() &&
        !GameManager::sharedState()->getPlayLayer()->getCleanReset()) {
        CCBlink* blink = CCBlink::create(0.4f,4);
        CCShow* show = CCShow::create();
        CCSequence* sequence = CCSequence::create(blink,show,0);
        runAction(sequence);
        for (int i = 0; i < 4; ++i)
            runAction(CCSequence::create(CCDelayTime::create(i * 0.1f),
                CCCallFunc::create(this,static_cast<void (CCObject::*)()>(&PlayerObject::spawnCircle)),0));
    }
    resetStreak();
    touchedObject(0);
    resetting = false;
}
