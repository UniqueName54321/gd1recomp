#include "vslots.h"

// Separate partial ABI view for the scene and PlayLayer factory. The base
// constructor, deleting destructor and initialization remain external.
namespace cocos2d {
enum CCObjectType { CCObjectTypePlayLayer = 5 };
class CCObject {
public:
    CCObject* autorelease();
};
class CCNode : public CCObject {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5)
    virtual void setObjType(CCObjectType);
    CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2)
    CELL(3,0) CELL(3,1) CELL(3,2) CELL(3,3) CELL(3,4) CELL(3,5)
    CELL(3,6) CELL(3,7) CELL(3,8) CELL(3,9) CELL(3,a)
    virtual void addChild(CCNode*);
};
class CCScene : public CCNode {
public:
    static CCScene* create();
};
}

class AppDelegate {
public:
    CELL(0,0) CELL(0,1) CELL(0,2) CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6)
    CELL(0,7) CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c)
    virtual void setScenePointer(cocos2d::CCNode*);
    static AppDelegate* get();
};
class GJGameLevel;
class PlayLayer : public cocos2d::CCObject {
public:
    static PlayLayer* create(GJGameLevel*);
    static cocos2d::CCScene* scene(GJGameLevel*);
};

cocos2d::CCScene* PlayLayer::scene(GJGameLevel* level) {
    cocos2d::CCScene* scene = cocos2d::CCScene::create();
    AppDelegate::get()->setScenePointer(scene);
    PlayLayer* layer = PlayLayer::create(level);
    scene->addChild(reinterpret_cast<cocos2d::CCNode*>(layer));
    scene->setObjType(cocos2d::CCObjectTypePlayLayer);
    return scene;
}
