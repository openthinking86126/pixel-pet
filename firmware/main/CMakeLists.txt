idf_component_register(SRCS "main.c" "../../core/pet.c" INCLUDE_DIRS "../../core"
    REQUIRES esp_lcd esp_driver_gpio esp_driver_spi esp_driver_usb_serial_jtag esp_timer)
