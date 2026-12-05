#include "end_level_ui.h"

using namespace cocos2d;
extern "C" unsigned arc4random();

#define END_UI_LITERAL(name,text) \
    static const char name[] __attribute__((section(".gd_end_ui_" #name))) = text
END_UI_LITERAL(awesome,"Awesome!");
END_UI_LITERAL(good,"Good Job!");
END_UI_LITERAL(well,"Well Done!");
END_UI_LITERAL(impressive,"Impressive!");
END_UI_LITERAL(amazing,"Amazing!");
END_UI_LITERAL(blank_title," ");
END_UI_LITERAL(practice_complete,"GJ_practiceComplete_001.png");
END_UI_LITERAL(level_complete,"GJ_levelComplete_001.png");
END_UI_LITERAL(attempts_format,"Attempts: %i");
END_UI_LITERAL(jumps_format,"Jumps: %i");
END_UI_LITERAL(gold_font,"goldFont.fnt");
END_UI_LITERAL(short_time,"%02d:%02d");
END_UI_LITERAL(long_time,"%02d:%02d:%02d");
END_UI_LITERAL(time_format,"Time: %s");
END_UI_LITERAL(big_font,"bigFont.fnt");
END_UI_LITERAL(practice_message,"Well done... Now try to complete it without any checkpoints!");
END_UI_LITERAL(replay_button,"GJ_replayBtn_001.png");
END_UI_LITERAL(menu_button,"GJ_menuBtn_001.png");
#undef END_UI_LITERAL

const char* EndLevelLayer::getEndText() {
    unsigned choice = arc4random() % 5;
    switch (choice) {
        case 1: return awesome;
        case 2: return good;
        case 3: return well;
        case 4: return impressive;
        case 5: return amazing;
        default: return awesome;
    }
}

void EndLevelLayer::showLayer(bool immediately) {
    panel->stopAllActions();
    layerVisible();
    if (immediately) {
        panel->setPosition(shownPosition);
        setOpacity(100);
        enterAnimFinished();
    } else {
        CCActionInterval* move = CCMoveTo::create(1.0f,shownPosition);
        move = CCEaseBounceOut::create(move);
        CCCallFunc* finished = CCCallFunc::create(this,
            static_cast<void (CCObject::*)()>(&GJDropDownLayer::enterAnimFinished));
        CCSequence* sequence = CCSequence::create(move,finished,0);
        panel->runAction(sequence);
        setOpacity(0);
        CCFadeTo* fade = CCFadeTo::create(1.0f,100);
        runAction(fade);
    }
}

void EndLevelLayer::exitLayer() {
    GJDropDownLayer::exitLayer();
}

void EndLevelLayer::onReplay() {
    exitLayer();
    GameManager::sharedState()->getPlayLayer()->runAction(CCSequence::create(
        CCDelayTime::create(0.5f),
        CCCallFunc::create(GameManager::sharedState()->getPlayLayer(),
            static_cast<void (CCObject::*)()>(&PlayLayer::fullReset)),0));
}

void EndLevelLayer::onMenu() {
    GameManager::sharedState()->getPlayLayer()->onQuit();
    exitLayer();
}

EndLevelLayer* EndLevelLayer::create() {
    EndLevelLayer* layer = new EndLevelLayer();
    if (layer && layer->init(blank_title,230.0f)) {
        layer->autorelease();
    } else if (layer) {
        delete layer;
        layer = 0;
    }
    return layer;
}

EndLevelLayer::~EndLevelLayer() {}

extern "C" const CCPoint gd10_end_ui_zero __attribute__((visibility("hidden")));

void EndLevelLayer::customSetup() {
    CCSize win = CCDirector::sharedDirector()->getWinSize();
    const char* headingFrame;
    if (GameManager::sharedState()->getPlayLayer()->getPracticeMode())
        headingFrame = practice_complete;
    else
        headingFrame = level_complete;
    CCSprite* heading = CCSprite::createWithSpriteFrameName(headingFrame);
    heading->setScale(0.8f);
    panel->addChild(heading,15);
    heading->setPosition(CCPoint(win.width / 2.0f,win.height / 2.0f + 65.0f));
    hiddenDecoration->setVisible(false);
    shownPosition = shownPosition + CCPoint(0.0f,5.0f);

    float lineHeight = 24.0f;
    float countScale = 0.8f;
    CCPoint curs = heading->getPosition() + CCPoint(0.0f,-35.0f);
    CCLabelBMFont* attempts = CCLabelBMFont::create(CCString::createWithFormat(attempts_format,
        GameManager::sharedState()->getPlayLayer()->getAttempts())->getCString(),gold_font,
        -1.0f,AlignLeft,gd10_end_ui_zero);
    panel->addChild(attempts,3);
    attempts->setPosition(curs);
    attempts->setLabelScale(countScale);

    CCLabelBMFont* jumps = CCLabelBMFont::create(CCString::createWithFormat(jumps_format,
        GameManager::sharedState()->getPlayLayer()->getJumps())->getCString(),gold_font,
        -1.0f,AlignLeft,gd10_end_ui_zero);
    panel->addChild(jumps,3);
    jumps->setPosition(attempts->getPosition() + CCPoint(0.0f,-lineHeight));
    jumps->setLabelScale(countScale);

    int elapsed = static_cast<int>(GameManager::sharedState()->getPlayLayer()->getClkTimer());
    int seconds = elapsed % 60;
    int minutes = (elapsed / 60) % 60;
    int hours = elapsed / 3600;
    const char* clock;
    if (hours == 0)
        clock = CCString::createWithFormat(short_time,minutes,seconds)->getCString();
    else
        clock = CCString::createWithFormat(long_time,hours,minutes,seconds)->getCString();
    CCLabelBMFont* timer = CCLabelBMFont::create(CCString::createWithFormat(time_format,clock)->getCString(),
        gold_font,-1.0f,AlignLeft,gd10_end_ui_zero);
    panel->addChild(timer,3);
    timer->setPosition(jumps->getPosition() + CCPoint(0.0f,-lineHeight));
    timer->setLabelScale(countScale);

    if (GameManager::sharedState()->getPlayLayer()->getPracticeMode()) {
        float practiceScale = 0.55f;
        TextArea* text = TextArea::create(blank_title,341.0f / practiceScale,0,CCPoint(0.5f,1.0f),big_font);
        panel->addChild(text);
        text->setScale(practiceScale);
        text->setLineSpace(34.0f);
        text->setPosition(CCPoint(win.width / 2.0f,win.height / 2.0f - 51.0f));
        text->setString(practice_message);
    } else {
        CCLabelBMFont* text = CCLabelBMFont::create(getEndText(),big_font,-1.0f,AlignLeft,gd10_end_ui_zero);
        panel->addChild(text,3);
        text->setPosition(CCPoint(win.width / 2.0f,win.height / 2.0f - 60.0f));
        float maxWidth = 346.0f;
        if (text->getContentSize().width > maxWidth)
            text->setLabelScale(maxWidth / text->getContentSize().width);
        text->setLabelScale(text->getScale() > 0.9f ? 0.9f : text->getScale());
    }

    menu = CCMenu::create();
    panel->addChild(menu,1);
    float buttonsY = win.height / 2.0f - 115.0f - 10.0f;
    float buttonsX = 100.0f;
    CCPoint menuPoint = menu->convertToNodeSpace(panel->convertToWorldSpace(CCPoint(win.width / 2.0f,buttonsY)));
    CCSprite* replayImage = CCSprite::createWithSpriteFrameName(replay_button);
    CCMenuItemSpriteExtra* replay = CCMenuItemSpriteExtra::create(replayImage,0,this,
        reinterpret_cast<void (CCObject::*)(CCObject*)>(&EndLevelLayer::onReplay));
    menu->addChild(replay);
    replay->setPosition(menuPoint + CCPoint(-buttonsX,0.0f));
    CCSprite* menuImage = CCSprite::createWithSpriteFrameName(menu_button);
    CCMenuItemSpriteExtra* quit = CCMenuItemSpriteExtra::create(menuImage,0,this,
        reinterpret_cast<void (CCObject::*)(CCObject*)>(&EndLevelLayer::onMenu));
    menu->addChild(quit);
    quit->setPosition(menuPoint + CCPoint(buttonsX,0.0f));
}
