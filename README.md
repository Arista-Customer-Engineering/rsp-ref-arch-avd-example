# Customer Name

[Lucid Drawing](#)

[Arista Design Spreadsheet](#)

# Building Customer Scripts

Run the `build.sh` shell script to build configuraitons. This script modifies AVD output slightly:

* Removes any `network client` configurations from sub-interfaces (Missing AVD Feature)
* Removes the `end` command from the end of scripts, which frustrates copy/pastes for customers
* Zips the customer files as `configs.zip` at the end for easy distribution.

# SP Enhancements over AVD `eos_designs`

There are new device types added in addition to the built-in `p`, `pe`, and `rr` types.

 * `pe_rr` - A collapsed PE that is also an MPLS EVPN Route Reflector (Overlay Server)

# Using the LucidChart Import Tool

There is alpha support for importing data from a LucidChart drawing. However, since LucidChart doesn't provide any consistent way to add metadata to a node we have to be careful in how we build our diagrams for the import tool to work.

The diagram used for import must only contain Arista elements and Underlay wiring, the script has no way to tell which stuff is or isn't in the topology.

## Making the Diagram

The LucidChart nodes must be Arista nodes copied from the [Tech Library](https://lucid.app/lucidchart/481b3df5-10c6-4942-a6d7-7b4cd43248d7/edit?from_internal=true).

### Example Diagram
![Lucid Example Image](lucid_how_to.png)

### Node Settings

The node itself can contain up to three items, separated by line-breaks (`shift-enter`) within the text field.

1. HOSTNAME
1. Platform (Model)
1. Node Type (used for vars, default is `pe`)

### Wiring

The wiring must be done in a very specific way. Each wire's direction (source and target node) determine which text field is used for which side of the link.

> **Tip** - Turning on the target arrow makes it easier to keep track of the source / target nodes.

You can add multiple text-fields to a link. You must specify at least two, and the first three are used as follows:

1. Source Router Interface
1. Target Router Interface
1. Link Profile (Optional, default is "Underlay")

#### Port-Channels

If you have a link that requires port-channels you must specify all links seperated by a line-break (`shift-enter`) within the text boxes. Notice how `EDGE-01` and `EDGE-02` have two interfaces per box, which will create a 2-by LAG group. Additionally that LAG will receive a link profile of "HIGH_METRICS".

### Exporting From Lucid

Once your diagram is finished, use the `File > Export > CSV of Shape Data` to download the CSV file.

## Running the Tool

The `import_lucid.py` script expects the argument containing the filename of the Lucid CSV file that was exported. By default the script will be in Dry-Run mode, and will only print out details about the topology it found.

```bash
(.venv) zfahner@zfahner avd-sp-template % python import_lucid.py -f lucid_test.csv          
--------------------------------------------------------------------------------
DRY RUN MODE -- No Rebuild Issued
--------------------------------------------------------------------------------
Found 3 nodes:
  Node(id='3', hostname='EDGE-01', type='pe', platform='7280CR3K-36A')
  Node(id='4', hostname='EDGE-02', type='pe', platform='7280CR3K-36A')
  Node(id='5', hostname='CORE-01', type='p', platform='7280CR3K-36A')

Found 3 links:
  Link(id=6, source_id=3, target_id=4, source_interfaces=['27/1', '25/1'], target_interfaces=['31/1', '29/1'], profile='HIGH_METRICS')
  Link(id=7, source_id=3, target_id=5, source_interfaces=['35/1'], target_interfaces=['33/1'], profile='Underlay')
  Link(id=8, source_id=5, target_id=4, source_interfaces=['33/1'], target_interfaces=['35/1'], profile='Underlay')

If the above data looks correct you can issue `--rebuild` to update the YAML files.

--------------------------------------------------------------------------------
```

Once you believe this is correct you can issue the `--rebuild` flag to update the invetory and MPLS YAML definitions.

> **WARNING** This is DESTRUCTIVE. All router defintions in the inventory, and in the MPLS YAML node defintions, as well as ALL underlay links will be rebuilt. Make a commit or backup _before_ you do this, you have been warned. This script does _not_ modify configurations outside of those sections, leaving the rest of your YAML intact.

> **NOTICE** If you have customer configurations , etc that rely upon node hostnames within the YAML files, these names will **NOT** be updated, as the script has no idea what to map what to. Any node-specific entries will need to be manually updated if nodes changed.

# Requirements & Installation

**Python3.12 must be installed prior to running the install script.**

Run the `./install.sh` shell script. This will create a Python Virtual Environment in `.venv` if it doesn't exist and will install the lastest version of AVD within the VENV.

### VS Code Python Environment

vsCode will detect the python environment automatically. If it doesn't, use Cmd-Shift-P and type "Python Envi" to select the environment.
