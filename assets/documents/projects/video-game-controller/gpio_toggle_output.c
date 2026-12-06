/*
 * Copyright (c) 2023, Texas Instruments Incorporated
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *
 * *  Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 *
 * *  Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 *
 * *  Neither the name of Texas Instruments Incorporated nor the names of
 *    its contributors may be used to endorse or promote products derived
 *    from this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
 * THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
 * PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
 * CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
 * EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
 * PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS;
 * OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
 * WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR
 * OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE,
 * EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 */

#include "ti_msp_dl_config.h"
#include <stdio.h>



static void uart_print(const char *s) {
    while (*s) {
        while (!DL_UART_Main_isTXFIFOEmpty(UART_0_INST)) {}
        DL_UART_Main_transmitData(UART_0_INST, *s++);
    }
}

int main(void) {
    SYSCFG_DL_init();

    NVIC_EnableIRQ(GPIO_BUTTONS_INT_IRQN);

    uint32_t ledPins[10] = {
        GPIO_LEDBAR_BAR_0_PIN, GPIO_LEDBAR_BAR_1_PIN,
        GPIO_LEDBAR_BAR_2_PIN, GPIO_LEDBAR_BAR_3_PIN,
        GPIO_LEDBAR_BAR_4_PIN, GPIO_LEDBAR_BAR_5_PIN,
        GPIO_LEDBAR_BAR_6_PIN, GPIO_LEDBAR_BAR_7_PIN,
        GPIO_LEDBAR_BAR_8_PIN, GPIO_LEDBAR_BAR_9_PIN,
    };

    char buf[64];
    uint32_t current_LeftVal  = 0;
    uint32_t current_RightVal = 0;

    DL_ADC12_enableConversions(ADC12_0_INST);
    DL_ADC12_enableConversions(ADC12_1_INST);

    // Startup: all LEDs on for 1 second
    DL_GPIO_setPins(GPIO_LEDBAR_PORT,
        ledPins[0]|ledPins[1]|ledPins[2]|ledPins[3]|ledPins[4]|
        ledPins[5]|ledPins[6]|ledPins[7]|ledPins[8]|ledPins[9]);
    delay_cycles(32000000);

    uart_print("--- Lab 6 Start ---\r\n");

    int inactive_count = 0;
    int chase_step     = 0;
    int pulse_on       = 0;

    #define INACTIVE_LIMIT    600
    #define JOYSTICK_DEADZONE 20

    while (1) {
        // --- Read buttons ---
        uint32_t raw_L = DL_GPIO_readPins(GPIO_BUTTONS_PORT, GPIO_BUTTONS_CLICKLEFT_BTN_PIN);
        uint32_t raw_R = DL_GPIO_readPins(GPIO_BUTTONS_PORT, GPIO_BUTTONS_CLICKRIGHT_BTN_PIN);
        current_LeftVal  = (raw_L == 0) ? 1 : 0;
        current_RightVal = (raw_R == 0) ? 1 : 0;

        // --- Read joystick X first, then Y (sequential, not simultaneous) ---
        uint16_t raw_x = 0, raw_y = 0;
        int16_t converted_x = 0, converted_y = 0;

        DL_ADC12_startConversion(ADC12_0_INST);
        while (DL_ADC12_getRawInterruptStatus(ADC12_0_INST, DL_ADC12_INTERRUPT_MEM0_RESULT_LOADED) == 0) {}
        DL_ADC12_clearInterruptStatus(ADC12_0_INST, DL_ADC12_INTERRUPT_MEM0_RESULT_LOADED);
        raw_x = DL_ADC12_getMemResult(ADC12_0_INST, DL_ADC12_MEM_IDX_0);

        DL_ADC12_startConversion(ADC12_1_INST);
        while (DL_ADC12_getRawInterruptStatus(ADC12_1_INST, DL_ADC12_INTERRUPT_MEM0_RESULT_LOADED) == 0) {}
        DL_ADC12_clearInterruptStatus(ADC12_1_INST, DL_ADC12_INTERRUPT_MEM0_RESULT_LOADED);
        raw_y = DL_ADC12_getMemResult(ADC12_1_INST, DL_ADC12_MEM_IDX_0);

        converted_x = (int16_t)((200.0f / 4095.0f) * (float)raw_x - 100.0f);
        converted_y = (int16_t)((200.0f / 4095.0f) * (float)raw_y - 100.0f);

        // --- Send UART with raw values for debugging ---
        sprintf(buf, "[jx:%d,jy:%d,a:%d,b:%d]\r\n",
        converted_x, converted_y, current_LeftVal, current_RightVal);
        uart_print(buf);

        // --- Inactivity tracking ---
        int joystick_centered = (converted_x > -JOYSTICK_DEADZONE && converted_x < JOYSTICK_DEADZONE &&
                                  converted_y > -JOYSTICK_DEADZONE && converted_y < JOYSTICK_DEADZONE);
        int no_buttons = (current_LeftVal == 0 && current_RightVal == 0);

        if (joystick_centered && no_buttons) {
            inactive_count++;
        } else {
            inactive_count = 0;
        }

        // --- Go to sleep after INACTIVE_LIMIT iterations of inactivity ---
        if (inactive_count >= INACTIVE_LIMIT) {
            uart_print("Going to sleep...\r\n");

            DL_GPIO_clearPins(GPIO_LEDBAR_PORT,
                ledPins[0]|ledPins[1]|ledPins[2]|ledPins[3]|ledPins[4]|
                ledPins[5]|ledPins[6]|ledPins[7]|ledPins[8]|ledPins[9]);

            __WFI();

            inactive_count = 0;
            chase_step     = 0;
            uart_print("Woke up!\r\n");

            DL_GPIO_setPins(GPIO_LEDBAR_PORT, ledPins[4] | ledPins[5]);
            continue;
        }

        // --- Non-blocking LED effects (one step per loop) ---
        if (converted_x < -JOYSTICK_DEADZONE) {
            // Chase left: advance one LED per loop iteration
            DL_GPIO_clearPins(GPIO_LEDBAR_PORT,
                ledPins[0]|ledPins[1]|ledPins[2]|ledPins[3]|ledPins[4]|
                ledPins[5]|ledPins[6]|ledPins[7]|ledPins[8]|ledPins[9]);
            DL_GPIO_setPins(GPIO_LEDBAR_PORT, ledPins[chase_step % 10]);
            chase_step++;
        }
        else if (converted_x > JOYSTICK_DEADZONE) {
            // Chase right: advance one LED per loop iteration
            DL_GPIO_clearPins(GPIO_LEDBAR_PORT,
                ledPins[0]|ledPins[1]|ledPins[2]|ledPins[3]|ledPins[4]|
                ledPins[5]|ledPins[6]|ledPins[7]|ledPins[8]|ledPins[9]);
            DL_GPIO_setPins(GPIO_LEDBAR_PORT, ledPins[9 - (chase_step % 10)]);
            chase_step++;
        }
        else if (current_LeftVal == 1 || current_RightVal == 1) {
            // Pulse: toggle center LEDs each loop iteration
            pulse_on = !pulse_on;
            if (pulse_on)
                DL_GPIO_setPins(GPIO_LEDBAR_PORT, ledPins[4] | ledPins[5]);
            else
                DL_GPIO_clearPins(GPIO_LEDBAR_PORT, ledPins[4] | ledPins[5]);
            chase_step = 0;
        }
        else {
            // Idle: center two LEDs on
            chase_step = 0;
            DL_GPIO_clearPins(GPIO_LEDBAR_PORT,
                ledPins[0]|ledPins[1]|ledPins[2]|ledPins[3]|
                ledPins[6]|ledPins[7]|ledPins[8]|ledPins[9]);
            DL_GPIO_setPins(GPIO_LEDBAR_PORT, ledPins[4] | ledPins[5]);
        }

        delay_cycles(512000); // ~16ms per loop = ~60Hz
    }
}

// ===== IRQ Handler =====
void GROUP1_IRQHandler(void) {
    switch (DL_Interrupt_getPendingGroup(DL_INTERRUPT_GROUP_1)) {
        case GPIO_BUTTONS_INT_IIDX:
            // Just wakes the device — main loop handles everything
            break;
    }
}