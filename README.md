# ogm-plugin-index

The list of plugins that [OpenGearManager](https://github.com/OpenGearManager/OpenGearManager) (OGM)
offers under "Get plugins" and in `ogm plugin available`. It is one file, [`index.json`](index.json),
which OGM reads from the `main` branch. A change is seen by everybody within a day.

A plugin does not have to be here to be used: OGM installs from the address of any repository
([docs/STORE.md](https://github.com/OpenGearManager/OpenGearManager/blob/main/docs/STORE.md)).

## Propose a plugin

1. Make it, from [ogm-plugin-template](https://github.com/OpenGearManager/ogm-plugin-template), and
   publish a release with the template's workflow. This must work:
   `ogm plugin install https://github.com/you/ogm-plugin-yours`.
2. Add an entry to `index.json`, in the order of the ids. Run `python3 check.py`.
3. Open a pull request. Say which devices you tried it with.

What we look at: the plugin is what the entry says, its source is in the repository and free to
use, releases are built from it by the workflow, and it does not do what users would not expect.
We do not check every version. OGM tells users that a plugin is not made by OpenGearManager and
asks whether they trust its author before it installs it. An entry goes when its plugin turns out
to be harmful or no longer works.

To report a harmful plugin, open an issue.

## Format

```json
{
  "format": 1,
  "plugins": [
    {
      "id": "lamp",
      "name": "Lamp",
      "description": "Desk lamps",
      "repository": "https://github.com/somebody/ogm-plugin-lamp",
      "platforms": ["linux-x86_64", "windows-x86_64"],
      "usb_ids": ["1234:00ff", "abcd"],
      "categories": ["light"]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `format` | 1. It goes up when a reader of the previous format would misunderstand the file; that OGM then keeps the list it has. New fields do not change it |
| `id` | As in the plugin's `ogm-plugin.toml`: `a-z`, `0-9`, `-` and `_`, at most 64. OGM installs nothing else from the repository. `actions` is part of OGM |
| `name`, `description` | Plain text, at most 80 and 400 characters |
| `repository` | `https://github.com/<owner>/<repository>`, nothing after it |
| `platforms` | What the releases are built for: `<operating system>-<architecture>` |
| `usb_ids` | Devices the plugin is for, as `vendor:product` or `vendor` in lower case hex. OGM suggests the plugin when one is connected, and the Linux package lets the user at them. Empty if there are none. Give a whole vendor only if you support most of its devices |
| `categories` | `audio`, `gpu`, `headset`, `keyboard`, `light`, `macropad`, `mouse`, `other` |

The newest version is not here: OGM reads it from the repository's latest release.

OGM ignores an entry that has something wrong and uses the others. `check.py` is stricter; it runs
for every pull request.

## License

MIT, see [LICENSE](LICENSE). The plugins have their own.
