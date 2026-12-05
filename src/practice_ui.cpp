#include "practice_ui.h"
using namespace cocos2d;
using CocosDenshion::SimpleAudioEngine;

extern "C" const ccColor3B gd10_practice_ui_black __attribute__((visibility("hidden")));
static const char quitSound[] __attribute__((section(".gd_practice_ui_quit_sound"))) = "quitSound_01.ogg";

PauseLayer::~PauseLayer() {}

PauseLayer* PauseLayer::create() {
    PauseLayer* layer = new PauseLayer();
    if (layer && layer->init()) {
        layer->autorelease();
    } else if (layer) {
        delete layer;
        layer = 0;
    }
    return layer;
}

void PauseLayer::onPracticeMode() {
    GameManager::sharedState()->getPlayLayer()->togglePracticeMode(true);
    onResume();
}

void PauseLayer::onNormalMode() {
    GameManager::sharedState()->getPlayLayer()->togglePracticeMode(false);
    onResume();
}

void PauseLayer::onAutoCheck() {
    GameManager::sharedState()->setAutoCheckpoints(!GameManager::sharedState()->getAutoCheckpoints());
}

void PauseLayer::onMusic() { GameManager::sharedState()->toggleMusic(); }
void PauseLayer::onFX() { GameManager::sharedState()->toggleFX(); }

void PauseLayer::onResume() {
    GameManager::sharedState()->getPlayLayer()->resume();
    removeMeAndCleanup();
}

void PauseLayer::onRestart() {
    GameManager::sharedState()->getPlayLayer()->resume();
    GameManager::sharedState()->getPlayLayer()->resetLevel();
    removeMeAndCleanup();
}

void PauseLayer::onEdit() {
    GameManager::sharedState()->getPlayLayer()->resume();
    GameManager::sharedState()->getPlayLayer()->stopAllActions();
    GameManager::sharedState()->getPlayLayer()->unscheduleAllSelectors();
    SimpleAudioEngine::sharedEngine()->stopBackgroundMusic(false);
    GJGameLevel* level = GameManager::sharedState()->getPlayLayer()->getLevel();
    CCDirector::sharedDirector()->replaceScene(CCTransitionFade::create(
        0.5f,LevelEditorLayer::scene(level),gd10_practice_ui_black));
}

void PauseLayer::onHelp() {
    TutorialLayer* help = TutorialLayer::create();
    help->show();
}

void PauseLayer::onQuit() {
    GameManager::sharedState()->getPlayLayer()->resume();
    GameManager::sharedState()->getPlayLayer()->onQuit();
    GameSoundManager::sharedManager()->playEffect(quitSound,1.0f,0.0f,0.7f);
}

void PauseLayer::keyBackClicked() {}
