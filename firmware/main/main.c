#include <string.h>
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "driver/usb_serial_jtag.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_vendor.h"
#include "esp_timer.h"
#include "esp_heap_caps.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "pet.h"

enum { DIN=11, CLK=12, CS=10, DC=9, RST=8, ROWS=12 };
static bool sent(esp_lcd_panel_io_handle_t io, esp_lcd_panel_io_event_data_t *event, void *arg) {
    BaseType_t wake=pdFALSE;
    xSemaphoreGiveFromISR((SemaphoreHandle_t)arg,&wake);
    return wake==pdTRUE;
}
static uint32_t millis(void) {return esp_timer_get_time()/1000;}
void app_main(void) {
    SemaphoreHandle_t done=xSemaphoreCreateBinary();
    uint16_t *frame=heap_caps_malloc(240*240*2,MALLOC_CAP_8BIT);
    uint16_t *strip=heap_caps_malloc(240*ROWS*2,MALLOC_CAP_DMA);
    ESP_ERROR_CHECK(done && frame && strip ? ESP_OK : ESP_ERR_NO_MEM);
    spi_bus_config_t spi={.sclk_io_num=CLK,.mosi_io_num=DIN,.miso_io_num=-1,
        .quadwp_io_num=-1,.quadhd_io_num=-1,.max_transfer_sz=240*ROWS*2};
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST,&spi,SPI_DMA_CH_AUTO));
    esp_lcd_panel_io_spi_config_t bus={.dc_gpio_num=DC,.cs_gpio_num=CS,
        .pclk_hz=26000000,.spi_mode=0,.trans_queue_depth=2,.lcd_cmd_bits=8,
        .lcd_param_bits=8,.on_color_trans_done=sent,.user_ctx=done};
    esp_lcd_panel_io_handle_t io;
    ESP_ERROR_CHECK(esp_lcd_new_panel_io_spi((esp_lcd_spi_bus_handle_t)SPI2_HOST,&bus,&io));
    esp_lcd_panel_dev_config_t config={.reset_gpio_num=RST,.rgb_ele_order=LCD_RGB_ELEMENT_ORDER_RGB,.bits_per_pixel=16};
    esp_lcd_panel_handle_t panel;
    ESP_ERROR_CHECK(esp_lcd_new_panel_st7789(io,&config,&panel));
    ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_invert_color(panel,true));
    ESP_ERROR_CHECK(esp_lcd_panel_disp_on_off(panel,true));
    usb_serial_jtag_driver_config_t usb=USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(usb_serial_jtag_driver_install(&usb));
    Pet pet={0}; Receiver rx={0};
    for (;;) {
        uint32_t start=millis();
        char bytes[128],reply[PET_LINE];
        int n=usb_serial_jtag_read_bytes(bytes,sizeof(bytes),0);
        for(int i=0;i<n;i++) if(pet_byte(&pet,&rx,bytes[i],start,reply))
            usb_serial_jtag_write_bytes(reply,strlen(reply),pdMS_TO_TICKS(40));
        pet_frame(&pet,start,frame);
        for(int y=0;y<240;y+=ROWS) {
            for(int j=0;j<240*ROWS;j++)strip[j]=__builtin_bswap16(frame[240*y+j]);
            ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel,0,y,240,y+ROWS,strip));
            ESP_ERROR_CHECK(xSemaphoreTake(done,pdMS_TO_TICKS(500)) ? ESP_OK : ESP_ERR_TIMEOUT);
        }
        uint32_t elapsed=millis()-start;
        vTaskDelay(elapsed<40 ? pdMS_TO_TICKS(40-elapsed)+1 : 1);
    }
}
