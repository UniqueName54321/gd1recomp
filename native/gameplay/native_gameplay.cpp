#include "gd10/native_gameplay.hpp"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <memory>
#include <stdexcept>
#include <utility>

#include "frames_abi.h"

namespace {
    // This adapter supplies only the services needed by the selected source.
    // It deliberately does not expose or emulate a binary Cocos2d-x ABI.
    namespace cocos2d {
        class CCObject {
        public:
            virtual ~CCObject() = default;
        };
        class Scope;
        thread_local Scope* currentScope = nullptr;

        class Scope {
            Scope* previous_ = currentScope;
            std::vector<std::unique_ptr<CCObject>> objects_;
        public:
            Scope() { currentScope = this; }
            Scope(const Scope&) = delete;
            Scope& operator=(const Scope&) = delete;
            ~Scope() { currentScope = previous_; }

            template<class T, class... Args>
            static T* make(Args&&... args) {
                auto value = std::make_unique<T>(std::forward<Args>(args)...);
                auto raw = value.get();
                currentScope->objects_.push_back(std::move(value));
                return raw;
            }
        };

        class CCString : public CCObject {
            std::string value_;
        public:
            explicit CCString(std::string value) : value_(std::move(value)) {}
            static CCString* create(const std::string& value) {
                return Scope::make<CCString>(value);
            }
            // The selected reconstructed call sites use only one integer.
            static CCString* createWithFormat(const char* format, int index) {
                const auto count = std::snprintf(nullptr, 0, format, index);
                if (count < 0) throw std::runtime_error("frame formatting failed");
                std::vector<char> text(static_cast<std::size_t>(count) + 1);
                std::snprintf(text.data(), text.size(), format, index);
                return Scope::make<CCString>(std::string(text.data(), count));
            }
            const char* getCString() const { return value_.c_str(); }
        };

        class CCArray : public CCObject {
            std::vector<CCObject*> objects_;
        public:
            static CCArray* create() { return Scope::make<CCArray>(); }
            int count() const { return static_cast<int>(objects_.size()); }
            void addObject(CCObject* object) { objects_.push_back(object); }
            CCObject* objectAtIndex(unsigned index) const {
                if (index >= objects_.size())
                    throw std::invalid_argument("object setup has a key without a value");
                return objects_[index];
            }
        };

        class CCDictionary : public CCObject {
        public:
            std::map<std::string, std::string> values;
            static CCDictionary* create() { return Scope::make<CCDictionary>(); }
            void setObject(const CCString* value, const char* key) {
                values.insert_or_assign(key, value->getCString());
            }
        };

        using CCPoint = gd10::native_gameplay::Point;
        struct CCSize { float width, height; };
        struct CCRect {
            CCPoint origin;
            CCSize size;
            static float CCRectGetMinX(const CCRect&);
            static float CCRectGetMinY(const CCRect&);
            static float CCRectGetMaxX(const CCRect&);
            static float CCRectGetMaxY(const CCRect&);
            static bool CCRectIntersectsRect(const CCRect&, const CCRect&);
            static bool CCRectContainsPoint(const CCRect&, const CCPoint&);
        };
    }

    class LevelTools {
    public:
        static int getAudioBPM(int);
        static const char* getAudioFileName(int);
    };
    class GameObject {
    public:
        static const char* keyToFrame(const char*);
        static const char* frameToKey(const char*);
        static const char* getBallFrame(int);
        static cocos2d::CCDictionary* stringSetupToDict(std::string);
    };
    class PlayerObject {
    public:
        bool gravityFlipped;
        double yVelocity, gravity;
        bool playerIsFalling();
    };
    class PlayLayer {
    public:
        int sectionForPos(cocos2d::CCPoint);
    };

    // Selected C++ definitions and constants, emitted unchanged from src/.
    #include "selected_sources.inc"

    std::string ownedInput(std::string_view value) {
        // The original splitters store positions in unsigned (32-bit) and
        // accept C strings. Refuse input that cannot be represented faithfully.
        if (value.find('\0') != std::string_view::npos ||
            value.size() >= static_cast<std::size_t>(std::numeric_limits<int>::max()))
            throw std::invalid_argument("input is not representable by the original API");
        return std::string(value);
    }

    cocos2d::CCRect adaptedRect(gd10::native_gameplay::Rect rect) {
        return {rect.origin, {rect.width, rect.height}};
    }
}

namespace gd10::native_gameplay {
int audioBpm(int track) { return LevelTools::getAudioBPM(track); }
std::string audioFileName(int track) { return LevelTools::getAudioFileName(track); }
std::string frameForKey(std::string_view key) {
    const auto text = ownedInput(key);
    // atoi has undefined behavior on overflow. Preserve decimal-prefix parsing
    // for supported keys, but pass overflowing inputs through unmapped.
    const auto decimal = std::strtoll(text.c_str(), nullptr, 10);
    if (decimal < std::numeric_limits<int>::min() || decimal > std::numeric_limits<int>::max())
        return text;
    return GameObject::keyToFrame(text.c_str());
}
std::string keyForFrame(std::string_view frame) {
    cocos2d::Scope scope;
    return GameObject::frameToKey(ownedInput(frame).c_str());
}
std::string ballFrame(int index) {
    cocos2d::Scope scope;
    return GameObject::getBallFrame(index);
}
std::vector<std::string> splitSceneRecords(std::string_view setup) {
    cocos2d::Scope scope;
    const auto* records = gd10_split_scene_records(ownedInput(setup).c_str(), ";");
    std::vector<std::string> result;
    result.reserve(static_cast<std::size_t>(records->count()));
    for (int i = 0; i < records->count(); ++i)
        result.emplace_back(static_cast<cocos2d::CCString*>(records->objectAtIndex(i))->getCString());
    return result;
}
std::map<std::string, std::string> parseObjectFields(std::string_view setup) {
    cocos2d::Scope scope;
    return std::move(GameObject::stringSetupToDict(ownedInput(setup))->values);
}
int sectionForX(float x) {
    const auto index = std::floor(x / 100.0f);
    if (!std::isfinite(index) || static_cast<double>(index) < std::numeric_limits<int>::min() ||
        static_cast<double>(index) > std::numeric_limits<int>::max())
        throw std::out_of_range("section index is not representable");
    return PlayLayer{}.sectionForPos({x, 0.0f});
}
bool isFalling(bool gravityFlipped, double yVelocity, double gravity) {
    return PlayerObject{gravityFlipped, yVelocity, gravity}.playerIsFalling();
}
bool rectContains(Rect rect, Point point) {
    return cocos2d::CCRect::CCRectContainsPoint(adaptedRect(rect), point);
}
bool rectIntersects(Rect left, Rect right) {
    return cocos2d::CCRect::CCRectIntersectsRect(adaptedRect(left), adaptedRect(right));
}
}
