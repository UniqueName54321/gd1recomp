#include "gd10/native_scene.hpp"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <map>
#include <memory>
#include <stdexcept>
#include <utility>

#include "frames_abi.h"

namespace {
namespace ns = gd10::native_scene;

int decimalInt(const char* value) {
    const auto n = std::strtoll(value, nullptr, 10);
    if (n < std::numeric_limits<int>::min() || n > std::numeric_limits<int>::max())
        throw std::out_of_range("setup integer is not representable");
    return static_cast<int>(n);
}

namespace cocos2d {
using ccColor3B = ns::Color;
struct CCPoint { float x = 0.0f, y = 0.0f; CCPoint() = default; CCPoint(float a, float b): x(a), y(b) {} };

enum { kCCPositionTypeGrouped };
class CCObject {
public:
    virtual ~CCObject() = default;
    void autorelease();
    // Scene-plan values have an operation-wide owner, not Cocos refcounts.
    void release() {}
};
thread_local std::vector<std::unique_ptr<CCObject>>* activePool = nullptr;
struct Pool {
    std::vector<std::unique_ptr<CCObject>> objects;
    decltype(activePool) old = activePool;
    Pool() { activePool = &objects; }
    ~Pool() { activePool = old; }
    Pool(const Pool&) = delete;
    Pool& operator=(const Pool&) = delete;
};
void CCObject::autorelease() {
    std::unique_ptr<CCObject> owned(this);
    activePool->push_back(std::move(owned));
}
template<class T, class... Args>
T* make(Args&&... args) {
    auto* p = new T(std::forward<Args>(args)...);
    p->autorelease();
    return p;
}
class CCString : public CCObject {
    std::string value_;
public:
    explicit CCString(std::string value) : value_(std::move(value)) {}
    static CCString* create(const std::string& value) { return make<CCString>(value); }
    static CCString* createWithFormat(const char* format, int index) {
        const int count = std::snprintf(nullptr, 0, format, index);
        if (count < 0) throw std::runtime_error("frame formatting failed");
        std::vector<char> buffer(static_cast<std::size_t>(count) + 1);
        std::snprintf(buffer.data(), buffer.size(), format, index);
        return make<CCString>(std::string(buffer.data(), count));
    }
    const char* getCString() const { return value_.c_str(); }
    int intValue() const { return decimalInt(getCString()); }
    bool boolValue() const;
    float floatValue() const {
        const float result = std::strtof(getCString(), nullptr);
        if (!std::isfinite(result)) throw std::out_of_range("nonfinite setup field");
        return result;
    }
};
class CCArray : public CCObject {
    std::vector<CCObject*> objects_;
public:
    static CCArray* create() { return make<CCArray>(); }
    int count() const { return static_cast<int>(objects_.size()); }
    void addObject(CCObject* value) { objects_.push_back(value); }
    CCObject* objectAtIndex(unsigned index) const {
        if (index >= objects_.size()) throw std::invalid_argument("unpaired setup field");
        return objects_[index];
    }
};
class CCDictionary : public CCObject {
    std::map<std::string, CCString*, std::less<>> values_;
    CCString missing_{""};
public:
    static CCDictionary* create() { return make<CCDictionary>(); }
    void setObject(CCString* value, const char* key) { values_.insert_or_assign(key, value); }
    CCString* objectForKey(const char* key) {
        const auto it = values_.find(key);
        return it == values_.end() ? nullptr : it->second;
    }
    CCString* valueForKey(const char* key) {
        const auto p = objectForKey(key);
        return p ? p : &missing_;
    }
};
}

// This classification slice never asks the adapter to create particles. The
// edit-mode gate skips only visual particle work in customSetup.
class GameManager {
public:
    static GameManager* sharedState() { static GameManager manager; return &manager; }
    bool getEditMode() const { return true; }
};
using cocos2d::CCPoint;
using cocos2d::kCCPositionTypeGrouped;
struct CCParticleSystemQuad {
    void setPositionType(int) { throw std::logic_error("unexpected particle request"); }
};

class GameObject : public cocos2d::CCObject {
    cocos2d::CCObject* particles = nullptr;
    cocos2d::CCObject* glow = nullptr;
public:
    ns::Object data{};
    int& objectKey = data.key;
    int& objectType = data.objectType;
    std::optional<int>& objectZ = data.objectZ;
    std::string& frame = data.frame;
    bool& blendAdditive = data.blendAdditive;
    bool& usePlayerColor = data.usePlayerColor;
    bool& shouldSpawn = data.shouldSpawn;
    bool& editorOnly = data.editorOnly;
    bool& invisible = data.invisible;
    float scaleModX = 1.0f, scaleModY = 1.0f;
    float collisionWidth = 0.0f, collisionHeight = 0.0f;
    bool dontTransform = false, tracksState = false, disabled = false;
    CCPoint particleOffset;
    CCParticleSystemQuad* createAndAddParticle(const char*, int) {
        throw std::logic_error("particle creation is outside the scene-plan adapter");
    }
    GameObject();
    ~GameObject() override;
    static const char* keyToFrame(const char*);
    static cocos2d::CCDictionary* stringSetupToDict(std::string);
    static GameObject* objectFromString(std::string);
    static GameObject* createObject(const char*);
    static GameObject* create(const char*);
    // Record the requested frame, without pretending that we created a sprite.
    bool init(const char* frame) { data.frame = frame; return true; }
    void setObjectKey(int k) { data.key = k; }
    int getObjectKey() const { return data.key; }
    void setObjectZ(int z) { data.objectZ = z; }
    // Glow needs real sprite/texture resources, not a scene plan.
    void addGlow() {}
    void customSetup();
    void setFlipX(bool b) { data.flipX = b; }
    void setFlipY(bool b) { data.flipY = b; }
    void setRotation(int r) { data.rotation = r; }
    void setStartRotation(int r) { data.startRotation = r; }
    void setStartPos(cocos2d::CCPoint p) { data.x = p.x; data.y = p.y; }
    void setTintColor(ns::Color color) { data.tint = color; }
    void setTintDuration(float duration) { data.tintDuration = duration; }
};
class RingObject {
public:
    static GameObject* create(const char* frame) {
        auto* record = GameObject::create(frame);
        record->data.ringFactory = true;
        return record;
    }
};
class LevelSettingsObject : public cocos2d::CCObject {
public:
    ns::LevelSettings data{};
    ns::Color& startBackground = data.background;
    ns::Color& startGround = data.ground;
    int& audioTrack = data.track;
    static LevelSettingsObject* create();
    static LevelSettingsObject* objectFromString(std::string);
    bool init();
    void setStartBGColor(ns::Color p) { data.background = p; }
    void setStartGColor(ns::Color p) { data.ground = p; }
    void setAudioTrack(int n) { data.track = n; }
};
class PlayLayer {
public:
    int sectionForPos(cocos2d::CCPoint);
};

extern "C" cocos2d::ccColor3B gd10_level_color3(unsigned char r, unsigned char g, unsigned char b) {
    return {r, g, b};
}
extern "C" cocos2d::ccColor3B gd10_object_color3(unsigned char r, unsigned char g, unsigned char b) {
    return {r, g, b};
}

namespace legacy_std {
    struct string : std::string {
        explicit string(const std::string& s) : std::string(s) {}
        unsigned find(const char* value) const {
            return static_cast<unsigned>(std::string::find(value));
        }
    };
}

// Isolate imported legacy C names from N1's independently composed adapter.
#define gd10_scene_string_equal gd10_n2_scene_string_equal
#define gd10_object_string_equal gd10_n2_object_string_equal
#define gd10_split_scene_records gd10_n2_split_scene_records
#define gd10_split_object_fields gd10_n2_split_object_fields
// Validate before native double-width atoi narrows; valid decimal-prefix
// behavior is unchanged. The include also contains the legacy declaration.
#define atoi gd10_n2_checked_atoi
extern "C" int gd10_n2_checked_atoi(const char* n) { return decimalInt(n); }
#include "selected_scene_sources.inc"
#undef atoi
#undef gd10_split_object_fields
#undef gd10_split_scene_records
#undef gd10_object_string_equal
#undef gd10_scene_string_equal

bool cocos2d::CCString::boolValue() const {
    return !value_.empty() && value_ != "0" && value_ != "false";
}
}

gd10::native_scene::ScenePlan gd10::native_scene::parseSetup(std::string_view setup) {
    if (setup.find('\0') != setup.npos ||
        setup.size() >= static_cast<std::size_t>(std::numeric_limits<int>::max()))
        throw std::invalid_argument("setup cannot be represented as a legacy C string");
    cocos2d::Pool levelPool;
    ScenePlan out;
    const std::string text(setup);
    if (text.empty() || text == " ") {
        out.settings = LevelSettingsObject::create()->data;
        return out;
    }
    const auto* records = gd10_n2_split_scene_records(text.c_str(), ";");
    out.settings = LevelSettingsObject::objectFromString(
        static_cast<cocos2d::CCString*>(records->objectAtIndex(0))->getCString())->data;
    out.objects.reserve(static_cast<std::size_t>(records->count() - 1));
    for (int i = 1; i < records->count(); ++i) {
        cocos2d::Pool recordPool;
        const auto* line = static_cast<cocos2d::CCString*>(records->objectAtIndex(i));
        auto* object = GameObject::objectFromString(line->getCString());
        const auto section = std::floor(object->data.x / 100.0f);
        if (!std::isfinite(section) || static_cast<double>(section) < std::numeric_limits<int>::min() ||
            static_cast<double>(section) > std::numeric_limits<int>::max())
            throw std::out_of_range("section index not representable");
        object->data.section = PlayLayer{}.sectionForPos({object->data.x,object->data.y});
        out.objects.push_back(std::move(object->data));
    }
    return out;
}
