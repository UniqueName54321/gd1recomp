#include "vslots.h"

// Isolated archival ABI: the dictionary implementation remains an import.
namespace std {
template<class T> class char_traits;
template<class T> class allocator;
template<class T,class Traits=char_traits<T>,class Alloc=allocator<T> > class basic_string {
    T* storage;
public:
    ~basic_string();
};
typedef basic_string<char> string;
}
class DS_Dictionary {
public:
    void setIntegerForKey(const char*,int);
    void setStringForKey(const char*,const std::string&);
    void setBoolForKey(const char*,bool);
    int getIntegerForKey(const char*);
    std::string getStringForKey(const char*);
    bool getBoolForKey(const char*);
};
enum GJLevelType { archiveLevelTypeZero };

class GJGameLevel {
    unsigned char prefix[0x128-4];
    int levelID;
    std::string levelName;
    std::string levelDescription;
    std::string levelString;
    std::string userName;
    int userID;
    int difficulty;
    int audioTrack;
    int ratings;
    int ratingsSum;
    int downloads;
    int completes;
    bool isEditable;
    bool isVerified;
    bool isUploaded;
    unsigned char reserved15b[0x1];
    int levelVersion;
    int gameVersion;
    int attempts;
    int normalPercent;
    int practicePercent;
    int likes;
    int levelLength;
    unsigned char reserved178[0x24];
    GJLevelType levelType;
public:
    ROW(0)
    ROW(1)
    ROW(2)
    ROW(3)
    CELL(4,0)
    CELL(4,1)
    CELL(4,2)
    CELL(4,3)
    CELL(4,4)
    CELL(4,5)
    CELL(4,6)
    CELL(4,7)
    CELL(4,8)
    CELL(4,9)
    CELL(4,a)
    virtual void setLevelID(int);
    CELL(4,c)
    virtual void setLevelName(std::string);
    CELL(4,e)
    virtual void setLevelDesc(std::string);
    CELL(5,0)
    virtual void setLevelString(std::string);
    CELL(5,2)
    virtual void setUserName(std::string);
    CELL(5,4)
    virtual void setUserID(int);
    CELL(5,6)
    virtual void setDifficulty(int);
    CELL(5,8)
    virtual void setAudioTrack(int);
    CELL(5,a)
    virtual void setRatings(int);
    CELL(5,c)
    virtual void setRatingsSum(int);
    CELL(5,e)
    virtual void setDownloads(int);
    CELL(6,0)
    virtual void setCompletes(int);
    CELL(6,2)
    virtual void setIsEditable(bool);
    CELL(6,4)
    virtual void setIsVerified(bool);
    CELL(6,6)
    virtual void setIsUploaded(bool);
    CELL(6,8)
    virtual void setLevelVersion(int);
    CELL(6,a)
    virtual void setGameVersion(int);
    CELL(6,c)
    virtual void setAttempts(int);
    CELL(6,e)
    virtual void setNormalPercent(int);
    CELL(7,0)
    virtual void setPracticePercent(int);
    CELL(7,2)
    virtual void setLikes(int);
    CELL(7,4)
    virtual void setLevelLength(int);
    CELL(7,6)
    CELL(7,7)
    CELL(7,8)
    CELL(7,9)
    CELL(7,a)
    virtual void setLevelType(GJLevelType);
    static GJGameLevel* create();
    static GJGameLevel* createWithCoder(DS_Dictionary*);
    void encodeWithCoder(DS_Dictionary*);
};

#define CODEC_KEY(k) static const char key_##k[] __attribute__((section(".gd_level_archive_" #k))) = #k
CODEC_KEY(kCEK);
CODEC_KEY(k1);
CODEC_KEY(k2);
CODEC_KEY(k3);
CODEC_KEY(k4);
CODEC_KEY(k5);
CODEC_KEY(k6);
CODEC_KEY(k7);
CODEC_KEY(k8);
CODEC_KEY(k9);
CODEC_KEY(k10);
CODEC_KEY(k11);
CODEC_KEY(k12);
CODEC_KEY(k13);
CODEC_KEY(k14);
CODEC_KEY(k15);
CODEC_KEY(k18);
CODEC_KEY(k19);
CODEC_KEY(k20);
CODEC_KEY(k22);
CODEC_KEY(k23);
CODEC_KEY(k21);
CODEC_KEY(k16);
CODEC_KEY(k17);
#undef CODEC_KEY

void GJGameLevel::encodeWithCoder(DS_Dictionary* data) {
    data->setIntegerForKey(key_kCEK,4);
    data->setIntegerForKey(key_k1,levelID);
    data->setStringForKey(key_k2,levelName);
    data->setStringForKey(key_k3,levelDescription);
    data->setStringForKey(key_k4,levelString);
    data->setStringForKey(key_k5,userName);
    data->setIntegerForKey(key_k6,userID);
    data->setIntegerForKey(key_k7,difficulty);
    data->setIntegerForKey(key_k8,audioTrack);
    data->setIntegerForKey(key_k9,ratings);
    data->setIntegerForKey(key_k10,ratingsSum);
    data->setIntegerForKey(key_k11,downloads);
    data->setIntegerForKey(key_k12,completes);
    data->setBoolForKey(key_k13,isEditable);
    data->setBoolForKey(key_k14,isVerified);
    data->setBoolForKey(key_k15,isUploaded);
    data->setIntegerForKey(key_k18,attempts);
    data->setIntegerForKey(key_k19,normalPercent);
    data->setIntegerForKey(key_k20,practicePercent);
    data->setIntegerForKey(key_k22,likes);
    data->setIntegerForKey(key_k23,levelLength);
    data->setIntegerForKey(key_k21,levelType);
    data->setIntegerForKey(key_k16,levelVersion);
    data->setIntegerForKey(key_k17,gameVersion);
}

GJGameLevel* GJGameLevel::createWithCoder(DS_Dictionary* data) {
    GJGameLevel* level=create();
    level->setLevelID(data->getIntegerForKey(key_k1));
    level->setLevelName(data->getStringForKey(key_k2));
    level->setLevelDesc(data->getStringForKey(key_k3));
    level->setLevelString(data->getStringForKey(key_k4));
    level->setUserName(data->getStringForKey(key_k5));
    level->setUserID(data->getIntegerForKey(key_k6));
    level->setDifficulty(data->getIntegerForKey(key_k7));
    level->setAudioTrack(data->getIntegerForKey(key_k8));
    level->setRatings(data->getIntegerForKey(key_k9));
    level->setRatingsSum(data->getIntegerForKey(key_k10));
    level->setDownloads(data->getIntegerForKey(key_k11));
    level->setCompletes(data->getIntegerForKey(key_k12));
    level->setIsEditable(data->getBoolForKey(key_k13));
    level->setIsVerified(data->getBoolForKey(key_k14));
    level->setIsUploaded(data->getBoolForKey(key_k15));
    level->setAttempts(data->getIntegerForKey(key_k18));
    level->setNormalPercent(data->getIntegerForKey(key_k19));
    level->setPracticePercent(data->getIntegerForKey(key_k20));
    level->setLikes(data->getIntegerForKey(key_k22));
    level->setLevelLength(data->getIntegerForKey(key_k23));
    level->setLevelType(static_cast<GJLevelType>(data->getIntegerForKey(key_k21)));
    level->setLevelVersion(data->getIntegerForKey(key_k16));
    level->setGameVersion(data->getIntegerForKey(key_k17));
    return level;
}
