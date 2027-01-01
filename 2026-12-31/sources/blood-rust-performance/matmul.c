// macOS 15 or later: clang -O3 -std=c11 matmul.c -framework Accelerate -o matmul
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef void (*kernel)(int, const float *, const float *, float *);

static void ijk(int n, const float *restrict a, const float *restrict b, float *restrict c) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            for (int k = 0; k < n; k++)
                c[i*n+j] += a[i*n+k] * b[k*n+j];
}

static void ikj(int n, const float *restrict a, const float *restrict b, float *restrict c) {
    for (int i = 0; i < n; i++)
        for (int k = 0; k < n; k++)
            for (int j = 0; j < n; j++)
                c[i*n+j] += a[i*n+k] * b[k*n+j];
}

static void blas(int n, const float *a, const float *b, float *c) {
    cblas_sgemm(CblasRowMajor, CblasNoTrans, CblasNoTrans, n, n, n,
                1.0f, a, n, b, n, 1.0f, c, n);
}

// Small multiples of 1/8 keep every product and partial sum exact in float.
static float input(uint32_t *state) {
    *state = *state * 1664525u + 1013904223u;
    return ((int)(*state >> 28) - 8) / 8.0f;
}

static void measure(int n) {
    const size_t size = (size_t)n*n*sizeof(float);
    float *a = malloc(size), *b = malloc(size), *c = malloc(size), *ref = malloc(size);
    if (!a || !b || !c || !ref) exit(2);
    uint32_t seed = 171;
    for (int i = 0; i < n*n; i++) {
        a[i] = input(&seed);
        b[i] = input(&seed);
    }
    kernel run[] = {ijk, ikj, blas};
    const char *names[] = {"ijk", "ikj", "accelerate"};
    const int order[][3] = {{0,1,2},{1,2,0},{2,0,1},{2,1,0},{0,2,1},{1,0,2}};
    for (int round = 0; round <= 12; round++) {
        for (int pos = 0; pos < 3; pos++) {
            int id = round ? order[(round-1)%6][pos] : pos;
            memset(c, 0, size);
            uint64_t t = clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW);
            run[id](n, a, b, c);
            uint64_t elapsed = clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW) - t;
            if (!round && !pos) memcpy(ref, c, size);
            for (int i = 0; i < n*n; i++) {
                if (c[i] != ref[i]) {
                    fprintf(stderr, "Mismatch: %s, n=%d, element=%d\n", names[id], n, i);
                    exit(3);
                }
            }
            printf("%d,%d,%d,%s,%.6f\n", n, round, pos+1, names[id], elapsed/1e6);
        }
    }
    free(a); free(b); free(c); free(ref);
}

int main(void) {
    if (BLASSetThreading(BLAS_THREADING_SINGLE_THREADED) != 0 ||
        BLASGetThreading() != BLAS_THREADING_SINGLE_THREADED) {
        fprintf(stderr, "Cannot confirm single-threaded BLAS\n");
        return 1;
    }
    puts("n,round,position,method,ms");
    measure(500);
    measure(512);
    return 0;
}
