/* test/shim/ui/pebble.h — lo shim di sempre (../pebble.h) piu' la superficie grafica dell'SDK usata da ui_time.c, ui_time_rnd.h
 * e ui_digits.c (S22, catena T). Lo vede solo chi compila con -Ishim/ui: gli altri test host restano con lo shim di prima.
 * Tipi e firme sono quelli di pebble.h dell'SDK 4.44; le funzioni sono finte, in ../ui_gfx_fake.c, che al posto dei pixel
 * registra DOVE cade l'inchiostro. Le chiavi dei font e i numeri delle risorse sono valori qualsiasi ma distinti. */
#ifndef GALLERIA_TEST_SHIM_UI_PEBBLE_H
#define GALLERIA_TEST_SHIM_UI_PEBBLE_H

#include "../pebble.h"
#include <stdio.h>                       /* nell'SDK snprintf arriva con pebble.h */
#include <stdlib.h>

#if !defined(PBL_COLOR)                  /* lo shim di base finge sempre il colore */
#undef PBL_IF_COLOR_ELSE
#undef PBL_IF_BW_ELSE
#define PBL_IF_COLOR_ELSE(if_true, if_false) (if_false)
#define PBL_IF_BW_ELSE(if_true, if_false) (if_true)
#endif

#define GRect(x, y, w, h) ((GRect){{(x), (y)}, {(w), (h)}})
#define GSizeZero GSize(0, 0)

typedef union GColor8 { uint8_t argb; } GColor8;
typedef GColor8 GColor;
#define GColorClear        ((GColor8){ .argb = 0x00 })
#define GColorBlack        ((GColor8){ .argb = 0xC0 })
#define GColorOxfordBlue   ((GColor8){ .argb = 0xC1 })
#define GColorLightGray    ((GColor8){ .argb = 0xEA })
#define GColorPastelYellow ((GColor8){ .argb = 0xFE })
#define GColorWhite        ((GColor8){ .argb = 0xFF })

typedef enum {
  GBitmapFormat1Bit = 0, GBitmapFormat8Bit, GBitmapFormat1BitPalette, GBitmapFormat2BitPalette, GBitmapFormat4BitPalette,
  GBitmapFormat8BitCircular,
} GBitmapFormat;
typedef enum { GCompOpAssign = 0, GCompOpAssignInverted, GCompOpOr, GCompOpAnd, GCompOpClear, GCompOpSet } GCompOp;
typedef enum { GCornerNone = 0 } GCornerMask;
typedef enum { GOvalScaleModeFitCircle = 0, GOvalScaleModeFillCircle } GOvalScaleMode;
typedef enum { GTextOverflowModeWordWrap = 0, GTextOverflowModeTrailingEllipsis, GTextOverflowModeFill } GTextOverflowMode;
typedef enum { GTextAlignmentLeft = 0, GTextAlignmentCenter, GTextAlignmentRight } GTextAlignment;
typedef enum {
  PreferredContentSizeSmall = 0, PreferredContentSizeMedium, PreferredContentSizeLarge, PreferredContentSizeExtraLarge,
} PreferredContentSize;

typedef struct { int16_t top, right, bottom, left; } GEdgeInsets;
#define GEdgeInsets(v) ((GEdgeInsets){ (v), (v), (v), (v) })   /* ui_time.c usa solo la forma a un argomento */
#define TRIG_MAX_ANGLE 0x10000
#define DEG_TO_TRIGANGLE(a) (((a) * TRIG_MAX_ANGLE) / 360)

typedef struct GBitmap GBitmap;
typedef struct Layer Layer;
typedef const struct SysFont *GFont;     /* opaco nell'SDK (void *) */
typedef void GTextAttributes;
typedef void (*LayerUpdateProc)(Layer *layer, GContext *ctx);
typedef struct { uint32_t num_points; GPoint *points; } GPathInfo;
typedef struct GPath { uint32_t num_points; GPoint *points; int32_t rotation; GPoint offset; } GPath;

typedef enum { HealthMetricStepCount = 0 } HealthMetric;
typedef int32_t HealthValue;
typedef enum { HealthServiceAccessibilityMaskAvailable = 1 } HealthServiceAccessibilityMask;

#define FONT_KEY_GOTHIC_14_BOLD "RESOURCE_ID_GOTHIC_14_BOLD"
#define FONT_KEY_GOTHIC_18_BOLD "RESOURCE_ID_GOTHIC_18_BOLD"
#define FONT_KEY_GOTHIC_24_BOLD "RESOURCE_ID_GOTHIC_24_BOLD"
#define FONT_KEY_LECO_42_NUMBERS "RESOURCE_ID_LECO_42_NUMBERS"
#define FONT_KEY_LECO_60_BOLD_NUMBERS_AM_PM "RESOURCE_ID_LECO_60_BOLD_NUMBERS_AM_PM"

/* In fila e nell'ordine di gal_font_strip: numero - 0x2000 = 2 * strip + taglia (0 A, 1 B), come STRIP_INK di gen_strip_ink.py. */
#define RESOURCE_ID_DIGITS_ANTON_A        0x2000u
#define RESOURCE_ID_DIGITS_ANTON_B        0x2001u
#define RESOURCE_ID_DIGITS_BEBAS_A        0x2002u
#define RESOURCE_ID_DIGITS_BEBAS_B        0x2003u
#define RESOURCE_ID_DIGITS_BARLOW_A       0x2004u
#define RESOURCE_ID_DIGITS_BARLOW_B       0x2005u
#define RESOURCE_ID_DIGITS_FRANCOIS_A     0x2006u
#define RESOURCE_ID_DIGITS_FRANCOIS_B     0x2007u
#define RESOURCE_ID_DIGITS_STAATLICHES_A  0x2008u
#define RESOURCE_ID_DIGITS_STAATLICHES_B  0x2009u

GFont fonts_get_system_font(const char *font_key);
PreferredContentSize preferred_content_size(void);
GSize graphics_text_layout_get_content_size(const char *text, GFont const font, const GRect box,
                                            const GTextOverflowMode overflow_mode, const GTextAlignment alignment);
void graphics_draw_text(GContext *ctx, const char *text, GFont const font, const GRect box, const GTextOverflowMode overflow_mode,
                        const GTextAlignment alignment, GTextAttributes *text_attributes);

void graphics_context_set_antialiased(GContext *ctx, bool enable);
void graphics_context_set_stroke_color(GContext *ctx, GColor color);
void graphics_context_set_fill_color(GContext *ctx, GColor color);
void graphics_context_set_text_color(GContext *ctx, GColor color);
void graphics_context_set_stroke_width(GContext *ctx, uint8_t stroke_width);
void graphics_context_set_compositing_mode(GContext *ctx, GCompOp mode);
void graphics_fill_rect(GContext *ctx, GRect rect, uint16_t corner_radius, GCornerMask corner_mask);
void graphics_draw_line(GContext *ctx, GPoint p0, GPoint p1);
void graphics_draw_arc(GContext *ctx, GRect rect, GOvalScaleMode scale_mode, int32_t angle_start, int32_t angle_end);
GPoint gpoint_from_polar(GRect rect, GOvalScaleMode scale_mode, int32_t angle);
GRect grect_inset(GRect rect, GEdgeInsets insets);

GPath *gpath_create(const GPathInfo *init);
void gpath_destroy(GPath *gpath);
void gpath_move_to(GPath *path, GPoint point);
void gpath_draw_filled(GContext *ctx, GPath *path);
void gpath_draw_outline(GContext *ctx, GPath *path);

GBitmap *gbitmap_create_with_resource(uint32_t resource_id);
GBitmap *gbitmap_create_as_sub_bitmap(const GBitmap *base_bitmap, GRect sub_rect);
void gbitmap_destroy(GBitmap *bitmap);
GRect gbitmap_get_bounds(const GBitmap *bitmap);
void gbitmap_set_bounds(GBitmap *bitmap, GRect bounds);
GBitmapFormat gbitmap_get_format(const GBitmap *bitmap);
GColor *gbitmap_get_palette(const GBitmap *bitmap);
void graphics_draw_bitmap_in_rect(GContext *ctx, const GBitmap *bitmap, GRect rect);

Layer *layer_create(GRect frame);
void layer_destroy(Layer *layer);
void layer_add_child(Layer *parent, Layer *child);
void layer_set_update_proc(Layer *layer, LayerUpdateProc update_proc);
void layer_mark_dirty(Layer *layer);
GRect layer_get_bounds(const Layer *layer);
GRect layer_get_unobstructed_bounds(const Layer *layer);
Layer *window_get_root_layer(const Window *window);

const char *i18n_get_system_locale(void);
time_t time_start_of_today(void);
HealthServiceAccessibilityMask health_service_metric_accessible(HealthMetric metric, time_t time_start, time_t time_end);
HealthValue health_service_sum_today(HealthMetric metric);
BatteryChargeState battery_state_service_peek(void);
bool connection_service_peek_pebble_app_connection(void);

#endif /* GALLERIA_TEST_SHIM_UI_PEBBLE_H */
