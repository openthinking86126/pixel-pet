#pragma once
#include <stdint.h>
#include <stddef.h>
#define PET_W 240
#define PET_H 240
#define PET_LINE 64
typedef enum { EMPTY, ARRIVING, IDLE, PLAYING, NAPPING } Mood;
typedef struct { Mood mood; uint32_t since; } Pet;
typedef struct { char line[PET_LINE]; size_t used; int overflow; } Receiver;
// One response at most per byte. Provide PET_LINE bytes for the reply.
int pet_byte(Pet *pet, Receiver *rx, char next, uint32_t now, char *reply);
void pet_frame(Pet *pet, uint32_t now, uint16_t *rgb565);
const char *pet_state(Pet *pet, uint32_t now);
