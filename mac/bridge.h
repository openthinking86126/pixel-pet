#pragma once
#include <stdint.h>
int pp_open(const char *path);
void pp_close(int fd);
// Returns a nonnegative Mood on success. -1 is a timeout or transport error.
int pp_call(int fd, const char *cmd);
void pp_preview(uint32_t ms, int mood, uint8_t *rgba);
