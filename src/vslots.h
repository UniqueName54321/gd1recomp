// Deliberately unresolved virtual slots in partial ABI-only declarations.
// Numbered in hexadecimal; each is one 4-byte slot in the primary vtable.
#define SLOT_(n) virtual void slot_##n();
#define SLOT(n) SLOT_(n)
#define SLOT_JOIN_(r,c) r##c
#define SLOT_JOIN(r,c) SLOT_JOIN_(r,c)
#define CELL(r,c) SLOT(SLOT_JOIN(r,c))
#define ROW(r) CELL(r,0) CELL(r,1) CELL(r,2) CELL(r,3) \
               CELL(r,4) CELL(r,5) CELL(r,6) CELL(r,7) \
               CELL(r,8) CELL(r,9) CELL(r,a) CELL(r,b) \
               CELL(r,c) CELL(r,d) CELL(r,e) CELL(r,f)
