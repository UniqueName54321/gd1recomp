// Partial ABI views for the original percentage and completion stores.
namespace std {
template<class Char> class char_traits;
template<class T> class allocator {
public:
    allocator();
    ~allocator();
};
template<class Char, class Traits=char_traits<Char>, class Alloc=allocator<Char> >
class basic_string {
    Char* storage;
public:
    basic_string(const Char*,const Alloc& = Alloc());
    ~basic_string();
};
typedef basic_string<char> string;
}

namespace cocos2d {
void CCLog(const char*,...);
class CCObject { public: void retain(); };
class CCString : public CCObject {
public:
    static CCString* createWithFormat(const char*,...);
    const char* getCString() const;
    int intValue() const;
};
class CCDictionary : public CCObject {
public:
    static CCDictionary* create();
    void setObject(CCObject*,const std::string&);
    CCObject* objectForKey(const std::string&);
    const CCString* valueForKey(const std::string&);
};
}

class GJGameLevel {
    unsigned char beforeProgress[0x168];
    int normalPercent;
    int practicePercent;
public:
    void savePercentage(int,bool);
};

class DS_Dictionary {
public:
    void setDictForKey(const char*,cocos2d::CCDictionary*);
    cocos2d::CCDictionary* getDictForKey(const char*);
};

class GameManager {
public:
    static GameManager* sharedState();
    void reportAchievementWithID(const char*,int);
    void reportPercentageForLevel(int,int,bool);
};

class GameStatsManager {
    unsigned char beforeValues[0x128];
    cocos2d::CCDictionary* stats;
    cocos2d::CCDictionary* completed;
public:
    bool init();
    void firstSetup();
    void encodeDataTo(DS_Dictionary*);
    void dataLoaded(DS_Dictionary*);
    int getStat(const char*);
    void incrementStat(const char*);
    void checkAchievement(const char*);
    const char* getLevelKey(int,bool);
    bool hasCompletedLevel(int,bool);
    void completedLevel(int,bool);
};

#define STATS_LITERAL(name,text) \
    static const char name[] __attribute__((section(".gd_stats_" #name))) = text
STATS_LITERAL(practiceImproved,"New Practice Mode record! %i");
STATS_LITERAL(normalImproved,"New Normal Mode record! %i");
STATS_LITERAL(integerFormat,"%i");
STATS_LITERAL(customLevelFormat,"c_%i");
STATS_LITERAL(normalLevelFormat,"n_%i");
STATS_LITERAL(statCustomCompleted,"4");
STATS_LITERAL(statNormalCompleted,"3");
STATS_LITERAL(statsKey,"GS_value");
STATS_LITERAL(completedKey,"GS_completed");
STATS_LITERAL(custom01,"geometry.ach.custom01");
STATS_LITERAL(custom02,"geometry.ach.custom02");
STATS_LITERAL(jump01,"geometry.ach.jump01");
STATS_LITERAL(jump02,"geometry.ach.jump02");
STATS_LITERAL(attempt01,"geometry.ach.attempt01");
STATS_LITERAL(attempt02,"geometry.ach.attempt02");
STATS_LITERAL(level01Normal,"geometry.ach.level01b");
STATS_LITERAL(level02Normal,"geometry.ach.level02b");
STATS_LITERAL(level03Normal,"geometry.ach.level03b");
STATS_LITERAL(level04Normal,"geometry.ach.level04b");
STATS_LITERAL(level05Normal,"geometry.ach.level05b");
STATS_LITERAL(level06Normal,"geometry.ach.level06b");
STATS_LITERAL(level07Normal,"geometry.ach.level07b");
STATS_LITERAL(level01Practice,"geometry.ach.level01a");
STATS_LITERAL(level02Practice,"geometry.ach.level02a");
STATS_LITERAL(level03Practice,"geometry.ach.level03a");
STATS_LITERAL(level04Practice,"geometry.ach.level04a");
STATS_LITERAL(level05Practice,"geometry.ach.level05a");
STATS_LITERAL(level06Practice,"geometry.ach.level06a");
STATS_LITERAL(level07Practice,"geometry.ach.level07a");
#undef STATS_LITERAL

void GJGameLevel::savePercentage(int value,bool practice) {
    value=value>100?100:value;
    value=value<0?0:value;
    int previous=0;
    if (practice) previous=practicePercent;
    else previous=normalPercent;
    if (previous<value) {
        if (practice) {
            cocos2d::CCLog(practiceImproved,value);
            practicePercent=value;
        } else {
            cocos2d::CCLog(normalImproved,value);
            normalPercent=value;
        }
    }
}

void GameManager::reportPercentageForLevel(int level,int percent,bool practice) {
    const char* achievement=0;
    if (!practice) {
        switch (level) {
        case 1: achievement=level01Normal; break;
        case 2: achievement=level02Normal; break;
        case 3: achievement=level03Normal; break;
        case 4: achievement=level04Normal; break;
        case 5: achievement=level05Normal; break;
        case 6: achievement=level06Normal; break;
        case 7: achievement=level07Normal; break;
        default: return;
        case 0: return;
        }
    } else {
        switch (level) {
        case 1: achievement=level01Practice; break;
        case 2: achievement=level02Practice; break;
        case 3: achievement=level03Practice; break;
        case 4: achievement=level04Practice; break;
        case 5: achievement=level05Practice; break;
        case 6: achievement=level06Practice; break;
        case 7: achievement=level07Practice; break;
        default: return;
        case 0: return;
        }
    }
    sharedState()->reportAchievementWithID(achievement,percent);
}

bool GameStatsManager::init() { return true; }

void GameStatsManager::firstSetup() {
    stats=cocos2d::CCDictionary::create();
    stats->retain();
    completed=cocos2d::CCDictionary::create();
    completed->retain();
}

void GameStatsManager::encodeDataTo(DS_Dictionary* data) {
    data->setDictForKey(statsKey,stats);
    data->setDictForKey(completedKey,completed);
}

void GameStatsManager::dataLoaded(DS_Dictionary* data) {
    stats=data->getDictForKey(statsKey);
    stats->retain();
    completed=data->getDictForKey(completedKey);
    completed->retain();
}

int GameStatsManager::getStat(const char* key) {
    return stats->valueForKey(std::string(key))->intValue();
}

void GameStatsManager::incrementStat(const char* key) {
    stats->setObject(cocos2d::CCString::createWithFormat(integerFormat,getStat(key)+1),std::string(key));
    checkAchievement(key);
}

const char* GameStatsManager::getLevelKey(int level,bool custom) {
    const char* key;
    if (custom) key=cocos2d::CCString::createWithFormat(customLevelFormat,level)->getCString();
    else key=cocos2d::CCString::createWithFormat(normalLevelFormat,level)->getCString();
    return key;
}

bool GameStatsManager::hasCompletedLevel(int level,bool custom) {
    return completed->objectForKey(std::string(getLevelKey(level,custom))) != 0;
}

void GameStatsManager::completedLevel(int level,bool custom) {
    const char* key=getLevelKey(level,custom);
    if (!hasCompletedLevel(level,custom)) {
        completed->setObject(cocos2d::CCString::createWithFormat(integerFormat,1),std::string(key));
        if (custom) incrementStat(statCustomCompleted);
        else incrementStat(statNormalCompleted);
    }
}

extern "C" int atoi(const char*);
extern "C" float floorf(float);

void GameStatsManager::checkAchievement(const char* key) {
    int kind=atoi(key);
    switch(kind) {
    case 4: {
        int count=getStat(key);
        if (count>0) GameManager::sharedState()->reportAchievementWithID(custom01,100);
        int percent=static_cast<int>(floorf(static_cast<float>(count)/10.0f*100.0f));
        GameManager::sharedState()->reportAchievementWithID(custom02,percent);
        break;
    }
    case 1: {
        int count=getStat(key);
        int first=floorf(static_cast<float>(count)/1000.0f*100.0f)<100.0f?
                  static_cast<int>(floorf(static_cast<float>(count)/1000.0f*100.0f)):100;
        GameManager::sharedState()->reportAchievementWithID(jump01,first);
        int second=floorf(static_cast<float>(count)/10000.0f*100.0f)<100.0f?
                   static_cast<int>(floorf(static_cast<float>(count)/10000.0f*100.0f)):100;
        GameManager::sharedState()->reportAchievementWithID(jump02,second);
        break;
    }
    case 2: {
        int count=getStat(key);
        int first=floorf(static_cast<float>(count)/100.0f*100.0f)<100.0f?
                  static_cast<int>(floorf(static_cast<float>(count)/100.0f*100.0f)):100;
        GameManager::sharedState()->reportAchievementWithID(attempt01,first);
        int second=floorf(static_cast<float>(count)/500.0f*100.0f)<100.0f?
                   static_cast<int>(floorf(static_cast<float>(count)/500.0f*100.0f)):100;
        GameManager::sharedState()->reportAchievementWithID(attempt02,second);
        break;
    }
    }
}
