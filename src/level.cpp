#include "level_abi.h"

extern "C" cocos2d::CCArray* gd10_split_object_fields(const char*,const char*);
extern "C" bool gd10_object_string_equal(const std::string&,const std::string&);
extern "C" cocos2d::ccColor3B gd10_level_color3(unsigned char,unsigned char,unsigned char);

static const char fieldSeparator[] __attribute__((section(".gd_level_separator"))) = ",";
static const char ringFrame[] __attribute__((section(".gd_level_ring_frame"))) = "ring_01_001.png";
static const char ballFrameFormat[] __attribute__((section(".gd_level_ball_format"))) = "rod_ball_%02d_001.png";

cocos2d::CCDictionary* GameObject::stringSetupToDict(std::string setup) {
    cocos2d::CCDictionary *result=cocos2d::CCDictionary::create();
    cocos2d::CCArray *fields=gd10_split_object_fields(setup.c_str(),fieldSeparator);
    for (int i=0;i<fields->count();i+=2) {
        const char* key=static_cast<cocos2d::CCString*>(fields->objectAtIndex(i))->getCString();
        cocos2d::CCString* value=static_cast<cocos2d::CCString*>(fields->objectAtIndex(i+1));
        result->setObject(value,key);
    }
    return result;
}

GameObject* GameObject::createObject(const char* frame) {
    if (gd10_object_string_equal(std::string(frame),std::string(ringFrame)))
        return RingObject::create(frame);
    return GameObject::create(frame);
}

const char* GameObject::getBallFrame(int index) {
    index=index>2 ? 3 : (index<0 ? 0 : index);
    return cocos2d::CCString::createWithFormat(ballFrameFormat,index)->getCString();
}

bool LevelSettingsObject::init() {
    startBackground=gd10_level_color3(40,125,255);
    startGround=gd10_level_color3(0,102,255);
    audioTrack=0;
    return true;
}


GameObject* GameObject::create(const char* frame) {
    GameObject *result=new GameObject();
    if (result && result->init(frame)) {
        result->autorelease();
    } else if (result) {
        delete result;
        result=0;
    }
    return result;
}

LevelSettingsObject* LevelSettingsObject::create() {
    LevelSettingsObject *result=new LevelSettingsObject();
    if (result && result->init()) {
        result->autorelease();
    } else if (result) {
        delete result;
        result=0;
    }
    return result;
}

PlayLayer* PlayLayer::create(GJGameLevel *level) {
    PlayLayer *result=new PlayLayer();
    if (result && result->init(level)) {
        result->autorelease();
    } else if (result) {
        delete result;
        result=0;
    }
    return result;
}

std::string GJGameLevel::getLevelString() const { return levelString; }

static const char ks1[] __attribute__((section(".gd_level_ks1"))) = "kS1";
static const char ks2[] __attribute__((section(".gd_level_ks2"))) = "kS2";
static const char ks3[] __attribute__((section(".gd_level_ks3"))) = "kS3";
static const char ks4[] __attribute__((section(".gd_level_ks4"))) = "kS4";
static const char ks5[] __attribute__((section(".gd_level_ks5"))) = "kS5";
static const char ks6[] __attribute__((section(".gd_level_ks6"))) = "kS6";
static const char ka1[] __attribute__((section(".gd_level_ka1"))) = "kA1";

LevelSettingsObject* LevelSettingsObject::objectFromString(std::string setup) {
    cocos2d::CCDictionary *settings=GameObject::stringSetupToDict(setup);
    LevelSettingsObject *result=create();
    if (settings->objectForKey(ks1)) {
        int bgRed=settings->valueForKey(ks1)->intValue();
        int bgGreen=settings->valueForKey(ks2)->intValue();
        int bgBlue=settings->valueForKey(ks3)->intValue();
        result->setStartBGColor(gd10_level_color3(bgRed,bgGreen,bgBlue));
        int groundRed=settings->valueForKey(ks4)->intValue();
        int groundGreen=settings->valueForKey(ks5)->intValue();
        int groundBlue=settings->valueForKey(ks6)->intValue();
        result->setStartGColor(gd10_level_color3(groundRed,groundGreen,groundBlue));
        int track=settings->valueForKey(ka1)->intValue();
        result->setAudioTrack(track);
    }
    return result;
}
static const char key1[] __attribute__((section(".gd_level_key1"))) = "1";
static const char key2[] __attribute__((section(".gd_level_key2"))) = "2";
static const char key3[] __attribute__((section(".gd_level_key3"))) = "3";
static const char key4[] __attribute__((section(".gd_level_key4"))) = "4";
static const char key5[] __attribute__((section(".gd_level_key5"))) = "5";
static const char key6[] __attribute__((section(".gd_level_key6"))) = "6";
static const char key7[] __attribute__((section(".gd_level_key7"))) = "7";
static const char key8[] __attribute__((section(".gd_level_key8"))) = "8";
static const char key9[] __attribute__((section(".gd_level_key9"))) = "9";
static const char key10[] __attribute__((section(".gd_level_key10"))) = "10";
static const char bgTintFrame[] __attribute__((section(".gd_level_bg_tint"))) = "edit_eTintBGBtn_001.png";
static const char groundTintFrame[] __attribute__((section(".gd_level_ground_tint"))) = "edit_eTintGBtn_001.png";
extern "C" int atoi(const char*);
extern "C" cocos2d::ccColor3B gd10_object_color3(unsigned char,unsigned char,unsigned char);

GameObject* GameObject::objectFromString(std::string setup) {
    cocos2d::CCDictionary *dict=stringSetupToDict(setup);
    const char* key=dict->valueForKey(key1)->getCString();
    int objectKey=atoi(key);
    const char* frame=keyToFrame(key);
    float x=dict->valueForKey(key2)->intValue();
    float y=dict->valueForKey(key3)->intValue()+90.0f;
    bool flipX=dict->valueForKey(key4)->boolValue();
    bool flipY=dict->valueForKey(key5)->boolValue();
    int rotation=dict->valueForKey(key6)->intValue();
    GameObject *object=createObject(frame);
    object->setObjectKey(objectKey);
    if (object->getObjectKey()==9) object->setObjectZ(2);
    object->addGlow();
    object->customSetup();
    object->setFlipX(flipX);
    object->setFlipY(flipY);
    object->setRotation(rotation);
    object->setStartRotation(rotation);
    object->setStartPos(cocos2d::CCPoint(x,y));
    if (gd10_object_string_equal(std::string(frame),std::string(bgTintFrame))
        || gd10_object_string_equal(std::string(frame),std::string(groundTintFrame))) {
        int red=dict->valueForKey(key7)->intValue();
        int green=dict->valueForKey(key8)->intValue();
        int blue=dict->valueForKey(key9)->intValue();
        float duration=dict->valueForKey(key10)->floatValue();
        object->setTintColor(gd10_object_color3(red,green,blue));
        object->setTintDuration(duration);
    }
    return object;
}
