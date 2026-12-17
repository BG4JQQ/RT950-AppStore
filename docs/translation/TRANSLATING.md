# Translating the CEC RT-950 Manager

You need: the Manager, one text file, and 10 minutes to try it. No programming, no compiler, no account.

The texts of the program are in one file per language, `lang/xx.po` (the gettext format, used by thousands of programs). The Manager reads such a file when it
starts. You send the finished file back; it is built into the next version, and until then you (and anyone you give it to) can use it at once.

## Start

1. Take the file of your language, or make it from the template:
   - the language exists: take that file;
   - it does not exist: copy `template.pot` to `xx.po`. `xx` is the language code: `de`, `fr`, `es`, `it`, `ja`, `pl`, `pt-BR`, `ru`, `zh-CN`, `zh-TW` ...
2. In the Manager: **Settings > Language > Open the language folder**. Put your `.po` file there.
   (Windows: `%APPDATA%\CEC RT-950 Manager\lang`)
3. **Reload the language files** restarts the Manager. Choose your language in the list, press **Restart the Manager**.
4. Translate some texts, save, **Reload the language files**, look at the result. Repeat.

What you have not translated yet shows in English, so you can stop at any time and the program still works.

## Editing the file

Use **Poedit** (free, https://poedit.net, Windows / macOS / Linux) or any text editor that saves UTF-8 (Notepad, Notepad++, VS Code).

In a text editor an entry looks like this:

```
#. {0} = sel.Count, {1} = img.Length / 1024
#: SwList
msgid "Upload {0} broadcasts ({1} KB)?"
msgstr "{0} Sendungen hochladen ({1} KB)?"
```

- `msgid` is the English text. **Never change it**: it is the key.
- `msgstr` is your translation. Empty = English is shown.
- `#:` says on which page the text is, `#.` what stands in the places.

The head of the file (the first entry, with the empty `msgid ""`) has two lines for you:

```
"Last-Translator: Your name or callsign\n"
"X-Language-Name: Deutsch\n"
```

`X-Language-Name` is the name in the language list, written in your language.
The translator's name is shown in Settings. Please write no e-mail address there: the file is public.

## Rules

| In the text | What to do |
|---|---|
| `{0}`, `{1:0.0}`, `{2:N0}`, `{0:yyyy-MM-dd}` | A value is put here. Copy each one exactly, with everything between the braces. You may change their order. A translation with a missing or an extra place is not used (Settings shows how many). |
| `{{0}}` | Two braces = a real brace in the text. Keep both. |
| `\n` | A new line. Keep them where they are useful. |
| `\"` | A quotation mark inside the text: always with the backslash. `\\` is one backslash. |
| A space at the start or the end | The text is joined with another one. Keep the space (unless your language does not want it). |
| `…`, `·`, `→`, `✓` | Copy them. |
| Names: CEC RT-950, Dock, BasicApp, Basic Skin, CEC Radio, PC Audio, HamClock, WSJT-X, disk0, SPI, CAT, PTT, VFO, SSB, CTCSS, FT8, EXIT, PF1 + PF2 | Do not translate. |
| `Setting > Repeater Mode`, `App Settings > PC Audio > PC may key ON AIR` | Menu entries on the radio's screen. The radio shows them in English, so leave them in English. |
| File names, web addresses, CSV column names (`mhz,name,info`) | Do not translate. |

Buttons and table headings have little room: choose short words. Use the same word for the same thing everywhere (upload, download, backup, restore, channel, zone).
Use the polite form that programs usually have in your language, and the words radio amateurs in your country really use.

Texts that begin with *Examples* on the Assistant page ("Set up my new radio step by step", "Update the satellites" ...) are sent to the AI assistant as they are: write them as a user would say them.

## What to translate first

If you have only an hour, do the texts of these pages (see the `#:` line): `MainView`, `Main`, `Dashboard`, `Session`, `Apps`, `Channels`, `Backup`, `Prefs`, `Assistant`. These are what everybody sees. Then `SharedData`, `FmStations`, `SwList`, `Tle`, `UserInfo`, `Settings`. `Monitor`, `PcAudio`, `Remote`, `HamClock`, `Voice` and `Maps` are for special uses.

Not in the file, and English for now: the names of the radio's own settings (they are the radio's menu) and some technical error messages.

## Check before you send

- Settings > Language shows "N texts translated" and no line about texts that are not used.
- Open every page once. Look for texts that are cut off.
- Connect the radio (or look without one) and try one job, for example a backup: questions and messages are translated too.

Send the one `.po` file back. Nothing else is needed.

## New versions of the program

New texts are added to your file with an empty `msgstr`, your work stays. Texts the program does not use any more move to the end as `#~` lines: they come back by themselves if the text comes back.

---

## For the developer

- In code: `L.T("Save")`, `L.F($"{n} stations")` (key `{0} stations`); in axaml `{l:T 'Save'}`. The English text is the key; a fixed text in place, never a variable.
- `dotnet run --project tools/LangTool -- wrap` lists user texts that are not marked yet, `-- wrap --write` marks them.
- `dotnet run --project tools/LangTool -- update` writes `lang/template.pot` and brings every `lang/*.po` up to date. Run it before each release and after a translator's file came in.
- `dotnet run --project tools/LangTool -- check` finds wrong places, double entries and unmarked texts (exit code 1).
- `dotnet run --project tools/LangTool -- new de Deutsch` starts a language.
- `lang/*.po` are built into the program at compile time (embedded resource). A file in `lang` next to the program and then one in the user's folder win over it, text by text.
- `CECMGR_LANG=de` starts the Manager in a language without changing the choice (screenshots).
- The assistant's tool texts (`AssistantTools.cs`, `Cec.Core/Ai`) stay English: they are for the language model. It answers in the user's language by itself.
