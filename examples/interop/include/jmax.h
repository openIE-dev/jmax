#ifndef JMAX_BRIDGE_H
#define JMAX_BRIDGE_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

/* ABI 1. A successful object constructor returns an owning, nonzero handle.
 * Each handle has one owner. jm_clone returns a separate owner. Never free a
 * handle with free(). jm_release consumes it, and later calls with it fail.
 * Operations are thread safe. Calls that already acquired a reference may
 * finish after a concurrent release. No input pointer is retained.
 * Buffers belong to the caller. They must be aligned, initialized on input
 * and valid for their declared element count during the call. Null input is
 * allowed for zero count. Copy routines accept (NULL,0) as a length query.
 * A short output buffer remains unchanged. Error messages are inline UTF-8.
 */
typedef uint64_t jm_handle;
typedef struct { uint64_t value; int32_t code; char message[244]; } jm_reply;
enum jm_error { JM_OK, JM_INVALID, JM_CLOSED, JM_TYPE, JM_SHAPE, JM_BUFFER,
                JM_LIMIT, JM_MODEL, JM_INTERNAL };
enum jm_operation { JM_ADD, JM_SUB, JM_MUL, JM_DIV, JM_MATMUL };
enum jm_transform_op { JM_RESHAPE, JM_PERMUTE, JM_SUM, JM_MEAN };
enum jm_document { JM_TABLE, JM_LEARN };
enum jm_group_op { JM_GROUP_SUM, JM_GROUP_MEAN, JM_GROUP_COUNT,
                   JM_GROUP_MIN, JM_GROUP_MAX, JM_GROUP_MEDIAN };

uint32_t jm_abi(void);
jm_reply jm_live(void);
jm_reply jm_clone(jm_handle id);
jm_reply jm_release(jm_handle id);
/* C-order doubles. Scalar shape is () with a single value. */
jm_reply jm_array(const size_t *shape, size_t rank, const double *data, size_t length);
jm_reply jm_shape(jm_handle id, size_t *shape, size_t capacity);
jm_reply jm_values(jm_handle id, double *data, size_t capacity);
jm_reply jm_binary(jm_handle left, jm_handle right, uint32_t op);
jm_reply jm_transform(jm_handle id, uint32_t op, const size_t *args, size_t count);
/* JSON uses explicit byte lengths without a NUL terminator. Columns and axes
 * are zero-based. Missing numeric entries become NaN on extraction. */
jm_reply jm_parse(uint32_t op, const uint8_t *json, size_t bytes);
jm_reply jm_json(jm_handle id, uint8_t *dest, size_t capacity);
jm_reply jm_column(jm_handle table, size_t column);
jm_reply jm_append(jm_handle table, const uint8_t *name, size_t bytes, jm_handle vector);
jm_reply jm_group(jm_handle table, size_t key, size_t value, uint32_t op);
#ifdef __cplusplus
}
#endif
#endif
