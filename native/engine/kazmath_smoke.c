/* Linux smoke test for portable upstream math sources, not the Cocos engine. */
#include <math.h>
#include <stdio.h>
#include <kazmath/mat4.h>
#include <kazmath/vec3.h>

int main(void) {
    const float quarter_turn = 1.57079632679f;
    kmMat4 rotate, translate, transform;
    kmVec3 in, out;
    kmVec3Fill(&in, 3.0f, 0.0f, 1.0f);
    kmMat4RotationZ(&rotate, quarter_turn);
    kmMat4Translation(&translate, 5.0f, -2.0f, 4.0f);
    kmMat4Multiply(&transform, &translate, &rotate);
    kmVec3TransformCoord(&out, &in, &transform);
    if (!(fabsf(out.x - 5.f) + fabsf(out.y - 1.f) + fabsf(out.z - 5.f) <= 0.0001f)) {
        fputs("Upstream matrix/vector check failed.\n", stderr);
        return 1;
    }
    puts("Verified native Linux Kazmath rotation, translation, composition and point transform.");
    return 0;
}
