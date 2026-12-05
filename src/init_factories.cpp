#include "vslots.h"
namespace std {
template<class Char> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class Char, class Traits=char_traits<Char>, class Alloc=allocator<Char> >
class basic_string {
    Char *storage;
public:
    basic_string(const Char *, const Alloc& = Alloc());
    basic_string(const basic_string&);
    ~basic_string();
    basic_string& operator=(const Char*);
    const Char* c_str() const;
    unsigned find(const Char*,unsigned) const;
};
typedef basic_string<char> string;
}

namespace cocos2d {
class CCObject {
public:
    CCObject* autorelease();
};
}
class PlayLayer;


// Partial layouts only. Constructors are resolved to the pinned executable
// by the verifier, not substituted with the declarations' synthetic bodies.
class InitializationAllocObject : public cocos2d::CCObject {
public:
    virtual void reservedCCObjectSlot();
    virtual ~InitializationAllocObject();
};

class GameEffectsManager : public InitializationAllocObject {
    unsigned char base[0x128-4];
    PlayLayer* playLayer; // non-owning back-reference, +0x128
public:
    bool init(PlayLayer*);
    virtual ~GameEffectsManager();
    static GameEffectsManager* create(PlayLayer*);
};

class AudioEffectsLayer : public InitializationAllocObject {
    unsigned char fields[0x1cd-4]; // three bytes of tail padding, sizeof = 0x1d0
public:
    bool init(std::string);
    virtual ~AudioEffectsLayer();
    static AudioEffectsLayer* create(std::string);
};

class UILayer : public InitializationAllocObject {
    unsigned char fields[0x1c4-4];
public:
    CELL(0,3) CELL(0,4) CELL(0,5) CELL(0,6) CELL(0,7)
    CELL(0,8) CELL(0,9) CELL(0,a) CELL(0,b) CELL(0,c) CELL(0,d) CELL(0,e) CELL(0,f)
    ROW(1) ROW(2) ROW(3) ROW(4)
    CELL(5,0) CELL(5,1) CELL(5,2) CELL(5,3) CELL(5,4)
    virtual bool init();
    virtual ~UILayer();
    static UILayer* create();
};

GameEffectsManager* GameEffectsManager::create(PlayLayer* layer) {
    GameEffectsManager* result = new GameEffectsManager();
    if (result && result->init(layer)) {
        result->autorelease();
    } else if (result) {
        delete result;
        result = 0;
    }
    return result;
}

bool GameEffectsManager::init(PlayLayer* layer) {
    playLayer = layer;
    return true;
}

AudioEffectsLayer* AudioEffectsLayer::create(std::string effects) {
    AudioEffectsLayer* result = new AudioEffectsLayer();
    if (result && result->init(effects)) {
        result->autorelease();
        return result;
    }
    if (result) {
        delete result;
        result = 0;
    }
    return 0;
}

UILayer* UILayer::create() {
    UILayer* result = new UILayer();
    if (result && result->init()) {
        result->autorelease();
        return result;
    }
    if (result) {
        delete result;
        result = 0;
    }
    return 0;
}
