# Evolve Facilities

Evolve Facilities combines the full canonical CMDBuild 4.3.0 source with the **matching official openMAINT 2.4.2-4.3.0 application resources**. The openMAINT empty/demo database dumps contain the facility data models and configured workflows. This import therefore includes the application package required beyond the generic framework.

This product uses **Evolve Facilities co-branding alongside the required openMAINT branding**. Upstream's logo-retention terms prevent a fully unbranded redistribution without separate permission.

## Included material

| Material | Location | Provenance |
| --- | --- | --- |
| Complete CMDBuild source | `core/` | [Pat-srl/cmdbuild tag 4.3.0](https://github.com/Pat-srl/cmdbuild/tree/4.3.0), commit `1f224a1179339af57c572630799ddbc63d45ae81` |
| openMAINT application data model and workflows | `resources/database/empty.dump.xz` | Exact official `database/empty.dump`, compressed losslessly |
| openMAINT demo database | `resources/database/demo.dump.xz` | Exact official `database/demo.dump`, compressed losslessly |
| Reproducible branded runtime preparation | `deployment/prepare_runtime.py` | Downloads/verifies the matching official WAR and inserts the Evolve co-brand assets |
| Source/file inventories | `UPSTREAM.json`, `UPSTREAM_FILES.txt`, `resources/UPSTREAM.json` | Exact refs, source hashes, resource URLs and per-file hashes |

The official package is [openMAINT 2.4.2-4.3.0 on SourceForge](https://sourceforge.net/projects/openmaint/files/2.4/Core%20updates/openmaint-2.4-4.3.0/), released 14 October 2026. This pair was selected because canonical CMDBuild source tag 4.3.0 matches that actual openMAINT release. It supersedes the earlier proposed 2.4/4.2 pair.

The original resources ZIP SHA-256 is `482dea56bb62175cd34585b4354554ee3e0471290fd88c5f485379f2d20e996a`. The raw demo dump is 105,820,382 bytes, so both dumps are stored as lossless XZ archives (approximately 4.7 MB and 24 MB) with raw and compressed hashes. The approximately 386 MB compiled WAR is fetched during preparation and is excluded from Git.

## Connected Evolve co-brand

The vendored source adds an Evolve Facilities header label and document-title prefix and applies the green product palette to the openMAINT theme. Original openMAINT/CMDBuild logo components, artwork, legal notices and links remain unchanged.

For installation using the official compiled runtime, `prepare_runtime.py` injects a separate stylesheet and script into `ui/index.html`. The script adds the Evolve label to the real Ext JS application toolbar and prefixes the live page title. It does not replace or hide the upstream logo. All other original WAR entries are retained byte-for-byte at entry-content level.

## Prepare the installable runtime

Prerequisite for preparation: Python 3 with its standard library and network access to SourceForge. From this directory:

```sh
python3 deployment/prepare_runtime.py
```

If you have already downloaded the exact official WAR:

```sh
python3 deployment/prepare_runtime.py --war /absolute/path/openmaint-2.4.2-4.3.0.war
```

The script requires the upstream WAR SHA-256 `e26f0da2c79cfb0cfe5b649778752d376a9783e07676a1e398064d1c92afc048`. It writes the co-branded `runtime/openmaint.war`, verifies and expands both database dumps, and records the produced runtime hash in `runtime/BUILD.json`. A checksum mismatch stops preparation. The generated runtime directory is ignored.

## Install and run

The pinned upstream release specifies **Java 25, Tomcat 11 and PostgreSQL 17**. Its documented minimum is 24 GB RAM for a simple combined installation; plan capacity for the application and database separately for substantial installations. The complete requirements and optional PostGIS, document-management and GIS services are in `core/README.md`.

On a host with those prerequisites, launch the official guided setup using the prepared runtime:

```sh
cd runtime
java -jar openmaint.war
```

Choose the verified `empty.dump` for a new organization, or `demo.dump` for an isolated evaluation. The guided setup configures the database and application. Change the supplied database's initial administrative credentials as part of setup before allowing other users to connect.

For a manual Tomcat deployment, deploy `runtime/openmaint.war` as the `openmaint` web application, load the selected supported database dump using the upstream procedure, and place the database configuration in `<tomcat>/conf/openmaint/database.conf`. The example is at `core/cmdbuild/src/main/webapp/WEB-INF/conf/database.conf_example`; provide the actual PostgreSQL URL and credentials. Keep this external configuration out of source control. See `core/README.md` and [the official technical documentation](https://docs.cmdbuild.org/docs/technical/system-configuration) for installation options.

A source rebuild additionally requires the upstream Maven/Sencha toolchain. The source tree includes the corresponding Java and Ext JS application code. Sencha Cmd is a separately licensed build tool; Ext JS and other included components retain their respective licenses, as documented upstream.

## Validation performed on 4 December 2026

- Verified canonical source tag/commit and recorded its 7,237 tracked files.
- Downloaded the official application resources ZIP and verified its published SHA-256.
- Extracted/recompressed both exact database dumps and verified their raw and compressed hashes.
- Downloaded the exact official WAR and verified its published SHA-256.
- Successfully ran the complete runtime-preparation script, including WAR injection and both database decompression/checksum checks.
- Compared original and branded WAR inventories: 4,311 original entries, zero removed entries, only `ui/index.html` changed, and only the two Evolve co-brand files added. All other entry CRCs and uncompressed sizes matched.
- Confirmed the source modifications leave upstream logo components, legal links and trademark notices intact.

The runtime has **not** been started against PostgreSQL and the database dumps have **not** been restored in this environment. Java 21 is available here; the release requires Java 25, and PostgreSQL/Tomcat are not provisioned. Login, workflow execution, reports, GIS integrations and visual browser behavior still need an installation smoke test before deployment. The models/workflows and preparation path are present; commissioning the live facility system remains outstanding.

## License and required branding

The canonical core is AGPL-3.0-only (`core/COPYING`). Preserve `core/README.md`, `core/TRADEMARKS.md`, all copyright notices and third-party licenses. The interactive UI must retain the required upstream logo and its clickable official URL. Do not remove, recolor or reshape upstream trademark artwork, combine it into a new trademark, or represent Evolve as the upstream author/owner/maintainer.

The official openMAINT terms are at [openmaint.org/en/download/license](https://www.openmaint.org/en/download/license). Provide corresponding source to network users of modified deployments under the AGPL, including applicable third-party source obligations. This import preserves co-branding rather than claiming an unrestricted white-label license.
