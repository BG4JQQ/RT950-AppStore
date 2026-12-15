# Installing CEC Dock on the RT-950 Pro (first install)

This guide walks you through the **first** installation of the CEC Dock firmware on a Radtel RT-950 Pro. It covers two situations in one place:

* a radio that has only ever run the **factory (stock) firmware**, and
* a radio that has **ever run third-party firmware** (firmware made by someone other than the manufacturer).

Follow the steps in order and you will be done in about **15 minutes**, including the backup.

![First install at a glance](img/flow.svg)

> **Important: have you ever run third-party firmware on this radio?**
> This applies even if the radio is back on stock firmware now. In that case you **must** clear the SPI flash with the **CEC SPI Tool** (**Step 3**) before installing CEC Dock. Do not skip it.

## Which path am I on?

| My radio… | What to do |
|---|---|
| has only ever run the factory firmware | Follow Steps 0-5. Look for the notes marked **Stock radios**. |
| has ever run third-party firmware | Follow Steps 0-5 and read the notes marked **Previously third-party**. **Step 3 is mandatory.** |

### Why the paths differ

Third-party firmware leaves its own data in the radio's storage memory (the SPI flash). If that data sits in the areas CEC Dock uses, Dock wrongly believes that a font or an app is already installed and does not work properly. A VFO value stored by that firmware can also show up after installation as a strange transmit offset such as `SHIFT +288.2`.

The SPI clear in Step 3 erases only the Dock areas, which the factory firmware never uses, so it is safe for the stock OS. It also sets the VFO SHIFT to off and OFFSET to 0, and writes the basic font and the SSB patch that the CEC firmware needs. Channels, radio settings, APRS, factory calibration, voice and the boot screen are **not** erased.

You can back up the whole SPI flash first (Step 2, about 7 minutes), and you can always return to your previous firmware (see [Returning to your previous firmware](#returning-to-your-previous-firmware)).

---

## What you need

| What | Notes |
|---|---|
| RT-950 Pro radio | Charge the battery to **50 % or more**. The radio must not switch off during installation. |
| Programming cable | USB serial cable (CH340 / CP210x / FTDI chip), plugged into the radio's speaker/microphone jack. |
| A computer | Windows 10 / 11, macOS, Linux, or Raspberry Pi 4 / 5 (64-bit OS). |
| CEC RT-950 Manager | You install it in Step 0. It contains every firmware file needed for the installation. |
| *(Previously third-party, optional)* A copy of your channels | Save your channels with your old firmware's own software. If the channel format differs, they are easier to enter again later. |

The keys used in this manual are shown below. The most important ones are **PF1** and **PF2**: they are **the two lowest buttons on the left side of the radio**.

![Keys used in this manual](img/radio_keys.svg)

---

## Step 0 - Install Manager and connect the cable

1. Unpack the Manager you downloaded.
   * **Windows:** extract `CECManager-<version>-win-x64.zip` to a folder (for example `Documents\CECManager`) and run `CECManager.exe`. If SmartScreen shows a warning, click **More info → Run anyway**. Keep the `apps`, `firmware` and `voicepacks` folders next to the executable; the firmware you will install is in the `firmware` folder.
   * **macOS / Linux / Raspberry Pi:** follow the `INSTALL-<platform>.md` file that came with the download.
2. Connect the cable to a USB port on the computer and to the radio.
3. Check the port. On Windows it looks like `COM3` or `COM5`, on Linux `/dev/ttyUSB0`, on macOS `/dev/cu.usbserial-…`. If no port appears, install the cable's driver (CH340: wch.cn, CP210x: Silicon Labs).
4. **Previously third-party:** close any other program that may hold the same port, such as another firmware's programming software (CPS) or a web tool.

---

## Entering firmware install mode (PF1 + PF2)

You use this twice, in Step 1 and Step 4. It starts the radio's own installer (the bootloader), so any firmware can be written no matter what is on the radio now. **This also works on top of third-party firmware.**

![Entering firmware install mode](img/update_mode.svg)

1. **Switch the radio off.**
2. Hold **PF1 and PF2** together (the two lowest buttons on the left side) and switch the radio on.
3. When **Update** (the install screen) appears, release the keys.

> If the radio starts normally instead of showing the install screen, switch it off, press the two keys **first**, and then switch it on.
>
> **Previously third-party:** if that still does not work, the other firmware may have replaced the bootloader as well. Restore the factory install mode as its author describes, then start this guide again from the beginning.

---

## Step 1 - Install the CEC SPI Tool (PF1 + PF2)

The CEC SPI Tool is a small service firmware with no radio functions. It backs up the radio's storage memory (the SPI flash) and clears the space CEC Dock will use.

1. Start the radio in the **Update** screen as described above.
2. In Manager's left menu, open the **Firmware** page.
3. Choose **CEC SPI Tool** in the list.
4. Select your cable's port under **Port**.
5. Tick **The radio is in the Update screen (flashing mode …)**.
6. Click **Update the firmware**, then **Update** in the confirmation window.
7. After about 15 seconds the radio restarts and shows the **CEC SPI TOOL** screen (see the picture in Step 3). Manager reconnects automatically and opens the **Backup & Restore** page.

> **Previously third-party:** if you are curious, press **1** on the radio. Each Dock area shows an orange **USED** if it holds data, or `-` if it is empty. A radio that ran third-party firmware usually shows several **USED** lines. Step 3 cleans them up.

---

## Step 2 - Back up (strongly recommended)

You need this backup if you ever want to return to your previous state. Do it once.

*Previously third-party: this saves the radio exactly as it is now, including the data the third-party firmware left behind.*

1. On Manager's **Backup & Restore** page, choose **Complete 4 MB**.
2. Click **Start backup**. It takes about 7 minutes. Do not unplug the cable.
3. When it finishes, the folder where the file was saved is shown at the bottom of the screen. Copy that file somewhere safe.

---

## Step 3 - SPI clear: CEC basic install

> **Previously third-party: this step is mandatory.** Run the SPI clear with the CEC SPI Tool before installing CEC Dock.

What this step does:

* It erases the **14 areas (1.9 MB)** that CEC Dock uses. Fonts, apps and files left by third-party firmware disappear here.
* It sets the VFO **SHIFT (repeater offset) to off and OFFSET to 0**. VFO frequency and tone are kept.
* It writes the **basic font** and the **SSB patch** that the CEC firmware needs, then reads them back to verify.
* It does **not** erase channels, radio settings, APRS, factory calibration, voice or the boot screen.

There are two ways to do it, and the result is the same. Use whichever you prefer.

**On the radio**

1. Press **MENU**. The selection screen appears.
2. **1 CEC basic install (default)** is already selected (marked with `>`). Leave it as it is. (`2 Erase only` only erases. Do not choose it unless you have a specific reason.)
3. Press **#** to start. (**EXIT** cancels.)

| Selection screen | Finished screen |
|---|---|
| ![SPI Tool selection screen](img/spitool_choose.png) | ![SPI Tool finished screen](img/spitool_done.png) |

**In Manager**

1. At the top of the **Backup & Restore** page, find the card **SPI tool: initialize the Dock areas** and check that **CEC basic install (recommended)** is selected.
2. Click **Initialize**, type `INIT` in the confirmation window and confirm.

After about 1 minute a green **Done: CEC basic install** appears at the bottom of the radio's screen, and the font (Standard font) and SSB lines in the list show **CEC**. That means it worked. If a red **FAILED** appears, run the step once more.

*Previously third-party:* every other line should show `-` (empty). To check, press **1** once more (the font and SSB lines are expected to show **USED** now).

---

## Step 4 - Install CEC Dock (PF1 + PF2)

For the first installation, use the file that contains **Dock + Basic Skin + CEC Radio** together.

1. **Switch the radio off.** The SPI Tool is switched off with the power switch.
2. Hold **PF1 + PF2** and switch on to enter the **Update** screen.
3. On Manager's **Firmware** page, choose **Dock release + CEC Radio (first install)**. Under the name you will see something like `CECRT950ProBase.BTF + basicskin.cpk + radio.cpk + SSB patch`.
4. Tick **The radio is in the Update screen (flashing mode …)**.
5. Click **Update the firmware**, then **Update**. This takes about 1 minute.
6. The radio restarts as CEC Dock and Manager reconnects automatically. Manager then installs the **Basic Skin** (main screen), **CEC Radio**, maps and so on by itself. The radio restarts a few times during this. Wait until Manager's progress display is finished.

---

## Step 5 - Check the result

* The radio's main screen is the CEC Basic Skin screen.
* **CEC Radio** is in the menu.
* No transmit offset such as `SHIFT +288.2` is shown on the main screen (in VFO mode).
* Manager's **Apps** page lists Basic Skin and CEC Radio as installed.
* **Previously third-party: check your channels.** If the other firmware stored channels in a different format, names or frequencies may look wrong. Check them on Manager's **Channels** page and fix them, or enter the channels you saved earlier again.

You are done. Later updates are made with the radio switched on as usual, from Manager's **Firmware** page using **Dock release** (install mode is not needed).

---

## If something goes wrong

| Symptom | What to do |
|---|---|
| The port is not in the list | Install the cable driver, try another USB port, make sure no other program is using the port (for example other firmware's CPS), and click **Refresh** in Manager. |
| `the radio did not enter the bootloader` | Check that the radio is on the **Update** screen, that **flashing mode** is ticked, and that the cable is fully inserted. |
| Writing the firmware stopped halfway | Do not worry: the installer (bootloader) is never changed. Enter the install screen again with PF1 + PF2 and repeat the same step. |
| SPI clear says **FAILED** | Run Step 3 once more. If it keeps failing, ask for help and include a photo of the screen. |
| **SHIFT** is shown after installation | In channel mode, that channel's own transmit frequency is different: check it in VFO mode or fix the channel. If it is also shown in VFO mode, Step 3 was skipped: start again from Step 1. |
| Broken font or odd-looking apps | Step 3 was skipped, or **Erase only** was chosen. Start again from Step 1 and choose **CEC basic install** in Step 3. |
| The main screen is empty | With Manager connected, open the **Apps** page. It offers to install what is missing: click **Install**. |

## Returning to your previous firmware

1. Enter the install screen with PF1 + PF2, then install **CEC SPI Tool** from Manager's **Firmware** page (same as Step 1).
2. Go to **Backup & Restore → Restore a backup**, choose the backup file from Step 2 and click **Restore to the radio**.
3. Enter the install screen with PF1 + PF2 again. On the **Firmware** page choose **Choose another .BTF file…** and install your previous firmware's .BTF file: the manufacturer's stock firmware, or your previous third-party firmware. (If that firmware only supports its own installation tool, use that tool.)

The factory calibration values (transmit power, squelch, battery) are never erased or overwritten in any step.
