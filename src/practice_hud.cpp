#include "vslots.h"

// Partial Android ABI view. The checkpoint menu and the pause menu have
// distinct visibility/enabled controls.
namespace cocos2d {
class CCNode {
public:
    ROW(0)
    CELL(1,0) CELL(1,1) CELL(1,2) CELL(1,3) CELL(1,4) CELL(1,5) CELL(1,6)
    CELL(1,7) CELL(1,8) CELL(1,9) CELL(1,a) CELL(1,b) CELL(1,c)
    virtual void setVisible(bool);
};
class CCMenu : public CCNode {
public:
    CELL(1,e) CELL(1,f)
    ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual void setEnabled(bool);
};
}

class PlayerObject {
public:
    void removePendingCheckpoint();
};

class PlayLayer {
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4) CELL(5,5)
    virtual PlayerObject* getPlayer() const;
    void pauseGame();
    void markCheckpoint();
    void removeLastCheckpoint();
};

class GameManager {
public:
    ROW(0) ROW(1) ROW(2) ROW(3)
    CELL(4,0) CELL(4,1) CELL(4,2) CELL(4,3) CELL(4,4) CELL(4,5) CELL(4,6)
    CELL(4,7) CELL(4,8) CELL(4,9) CELL(4,a) CELL(4,b) CELL(4,c) CELL(4,d)
    virtual PlayLayer* getPlayLayer() const;
    static GameManager* sharedState();
};

class UILayer {
    unsigned char prefix[0x1b4];
    cocos2d::CCMenu* checkpointMenu;
    cocos2d::CCMenu* pauseMenu;
public:
    void toggleCheckpointsMenu(bool);
    void onPause();
    void onCheck();
    void onDeleteCheck();
    void enableMenu();
    void disableMenu();
    void keyBackClicked();
};

void UILayer::toggleCheckpointsMenu(bool enabled) {
    checkpointMenu->setVisible(enabled);
}

void UILayer::onPause() {
    GameManager::sharedState()->getPlayLayer()->pauseGame();
}

void UILayer::onCheck() {
    GameManager::sharedState()->getPlayLayer()->markCheckpoint();
    GameManager::sharedState()->getPlayLayer()->getPlayer()->removePendingCheckpoint();
}

void UILayer::onDeleteCheck() {
    GameManager::sharedState()->getPlayLayer()->removeLastCheckpoint();
}

void UILayer::enableMenu() {
    pauseMenu->setEnabled(true);
}

void UILayer::disableMenu() {
    pauseMenu->setEnabled(false);
}

void UILayer::keyBackClicked() {
    onPause();
}
