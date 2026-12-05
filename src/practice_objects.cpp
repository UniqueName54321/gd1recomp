#include "vslots.h"

// Partial ABI view for resetting the ring's consumed flag and effect.
class GameObject {
protected:
    unsigned char prefix[0x30d-4];
    bool triggerConsumed;
public:
    ROW(0) ROW(1) ROW(2) ROW(3) ROW(4) ROW(5) ROW(6)
    CELL(7,0) CELL(7,1) CELL(7,2) CELL(7,3) CELL(7,4) CELL(7,5)
    CELL(7,6) CELL(7,7) CELL(7,8) CELL(7,9) CELL(7,a) CELL(7,b)
    virtual void powerOffObject();
    void resetObject();
};

class RingObject : public GameObject {
public:
    void resetObject();
};

void RingObject::resetObject() {
    GameObject::resetObject();
    triggerConsumed=false;
    powerOffObject();
}
