#!/usr/bin/env python3
"""Read-only memory-status reporter for Ollama-Experiments processes.

Adopter of the cross-repo Memory Status + Refusal Schema v1.0
(Strix Study slice F4e; schema: MimirAlloc repo ``docs/MEMORY_STATUS_SCHEMA_v1.md``,
slice F1; pattern: slices F2/F4c). The repo this lives in --
``hrabanazviking/RuneForgeAI-Ollama-Experiments`` -- is RuneForgeAI's
experiments project around Ollama: its own runtime surface is the OMF
layer (``forge/layer/omf_layer*.py`` and the duplicate under
``memory-forge/code/layer/``), a Python proxy that assembles a pinned
anchor + distilled memory band per session and forwards chat requests
to an Ollama upstream, plus the batch harness programs
(``forge/harness/omf_harness*.py``, ``omf_paired*.py``, ``om8_gate.py``).
Ollama itself is an EXTERNAL backend this project consumes over HTTP;
it is not this repo's process and its internals are not this producer's
surface. This reporter is a CONSUMER/reporter in schema terms: the
project governs no memory admission, keeps none of the seven accounting
counters of schema section 2.4 as counters, has no byte-class table, no
pressure rung, no op-rate budget, no GPU circuit, and issues no memory
refusals. Concepts this producer cannot supply are ABSENT (omitted and
named in ``declared_absences``), never zero-filled into a lie -- except
the honest empty refusal form below.

Read-only by construction (the E2 evidence-adapter discipline): this
module only reads files under /proc and /sys and writes the single JSON
document to stdout. It opens nothing for writing, sends no signal,
contacts no process over HTTP, and imports only the standard library.
In particular it never reads the layer's ``/omf/stats`` or
``/omf/health`` endpoints: those carry token counts and session counts,
not bytes, and an HTTP probe would be an interaction, not an
observation of /proc.

Host-observable counters only:
- per-process RSS from /proc/<pid>/status, emitted as
  ``resident_estimate`` (schema state 4) and labelled an estimate --
  a successful observation of RSS is not a residency measurement of the
  kind the schema's counter semantics describe, and nothing here upgrades
  an estimate into a measurement;
- per-client DRM totals from /proc/<pid>/fdinfo where the driver itself
  attributes them to a client of that process (deduped by drm-client-id),
  labelled with their fdinfo source (normally empty here: the layer is
  a CPU-only Python process);
- amdgpu VRAM/GTT sysfs totals as DEVICE-scope observations only. They
  are never attributed to any process;
- the target tree's established outbound TCP connections, emitted as
  ``backend_observations`` with ``relationship: "consumer_observation"``
  -- the layer consuming its Ollama upstream is observable only while a
  connection is actually established; well-known remote ports are
  labelled (11434 ollama, 11499 ollama-upstream-by-omf-default,
  11500 omf-layer). No open connection -> no observation. Config files,
  environment variables and the upstream default in the layer's source
  are NOT observations and are never read as ones;
- boot identity verbatim from /proc/sys/kernel/random/boot_id (a UUID
  string; the schema's uint64 ``boot_generation`` lease field is ABSENT
  for this producer -- no lease-carrying surface exists here, and a UUID
  is not fabricated into a uint64);
- host MemAvailable/MemTotal and memory PSI as platform observations,
  each with its source labelled.

Session state: the layer's per-session store (pinned anchors, fact
ledgers, raw shed turns) lives only inside the layer process; there is
no external surface a read-only /proc reporter can observe, and its
token budget / assembled-token estimates are token accounting, not
bytes. Both are declared ABSENT, never converted into bytes.

Refusals: Ollama-Experiments issues no memory refusals, so the reporter
emits the schema's honest empty form: ``refusals: []`` with
``refusal_capability: "absent_no_memory_admission"``. (Schema gap noted
for v1.1: v1.0 defines no explicit empty/absent refusal form for
consumer/reporters; absence + an empty list is the least-inventive
reading.)

Usage:
    python3 tools/memory_status_report.py [--pid PID] [--port 11500]
        [--proc-root /proc] [--sys-root /sys] [--pretty]

Without --pid, the target PID is discovered as the process listening
on --port (default 11500, the OMF layer's default ``OMF_PORT``) by
matching socket inodes in /proc/net/tcp* against /proc/<pid>/fd, or --
if nothing listens there -- by scanning /proc cmdlines for the repo's
entry-point program names (``omf_layer*.py``, ``omf_harness*.py``,
``omf_paired*.py``, ``om8_gate.py``). Read-only throughout; no
ss/netstat dependency. Nothing is ever started.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

SCHEMA_VERSION = "1.0"
PRODUCER = "ollama-experiments-memory-status-reporter"
MAX_PROCESSES = 32  # bounded: target + descendants, hard cap (schema 2.8 spirit)

# The repo's own entry-point program names (discovery by cmdline scan).
ENTRY_POINT_NAMES = (
    "omf_layer.py", "omf_layer_v2.py", "omf_layer_v3.py",
    "omf_harness.py", "omf_harness2.py",
    "omf_paired.py", "omf_paired2.py", "om8_gate.py",
)

# Well-known remote ports labelled on consumer observations. A label is
# a name for a port, never a claim about what answers there.
WELL_KNOWN_BACKEND_PORTS = {
    11434: "ollama",
    11499: "ollama-upstream-omf-default",
    11500: "omf-layer",
}

KNOWN_REFUSAL_CATEGORIES = (
    "stale_lease",
    "no_snapshot",
    "forecast_overflow",
    "exceeds_headroom",
    "byte_class_driver",
    "byte_class_system",
    "op_rate",
    "circuit_open",
    "retirement_refused",
    "generation_stale",
    "state_error",
)

DECLARED_ABSENCES = (
    "boot_generation_uint64: no lease-carrying surface; boot_id reported verbatim as a string instead",
    "controller_generation: no issuing controller/governor",
    "owner_scope_lease: no leases are issued (the study's lease-before-runner-spawn idea is not implemented in this repo); owner_scope names the observed tree only",
    "request_nonce: no lease requests",
    "freshness_window_ms: no admission freshness bound exists",
    "accounting_states_other_than_resident_estimate: Ollama-Experiments keeps no seven-state counters (schema 2.4 subset declared: resident_estimate only, labelled an estimate)",
    "session_state: the OMF layer's per-session store (pinned anchors, fact ledgers, raw shed turns) is in-process only, with no external surface a read-only /proc reporter can observe",
    "canonical_copy_bytes: the study's per-session canonical-copy bound has no byte surface here; the layer accounts in estimated tokens, and token counts are never converted into bytes",
    "token_budget: the layer's token budget and assembled-token estimates are token accounting, not a memory surface; not reported as bytes",
    "backend_internals: Ollama is an external backend consumed over HTTP; its runner processes and their memory are not this repo's surface -- only live consumer connections are observed",
    "pressure_rung: no pressure policy (schema 2.5 ABSENT for this producer class)",
    "byte_class_table: no byte classes, backends, or device GUID charges (schema 2.6 ABSENT); no grand total is computed or exposed",
    "reclaim_and_trim_counters: no pagepool (schema 2.7 ABSENT)",
    "fence_counters: no fence interface (schema 2.7 ABSENT)",
    "retirement_counters: no retirement ledger (schema 2.7 ABSENT)",
    "op_rate_counters: no operation-rate budget (schema 2.7 ABSENT)",
    "gpu_circuit_state: no GPU admission circuit (schema 2.7 ABSENT)",
    "refusal_object: Ollama-Experiments issues no memory refusals; empty form emitted (refusals == [])",
)


# --------------------------------------------------------------------------
# Refusal-object helpers (schema section 3, consumer side)
# --------------------------------------------------------------------------

def classify_refusal(obj):
    """Return a schema-conforming view of a refusal object.

    Unknown categories map to ``state_error`` with the original ``reason``
    preserved verbatim (schema section 1). An unrecognised major schema
    version is a ``state_error``, never a silent downgrade. Known objects
    pass through unchanged; unknown *fields* are ignored by callers, not
    treated as errors.
    """
    if not isinstance(obj, dict):
        return {"schema_version": SCHEMA_VERSION, "category": "state_error",
                "reason": "refusal_not_an_object", "retry_category": "terminal"}
    version = str(obj.get("schema_version", ""))
    major = version.split(".", 1)[0]
    if major != "1":
        return {"schema_version": SCHEMA_VERSION, "category": "state_error",
                "reason": str(obj.get("reason", "")),
                "retry_category": "terminal",
                "rejected_schema_version": version}
    if obj.get("category") not in KNOWN_REFUSAL_CATEGORIES:
        mapped = dict(obj)
        mapped["category"] = "state_error"
        return mapped
    return obj


def accepts_schema_version(version):
    """Admission-side check: only major version 1 is implemented."""
    return str(version).split(".", 1)[0] == "1"


# --------------------------------------------------------------------------
# /proc and /sys readers (all read-only; missing data -> None, never guessed)
# --------------------------------------------------------------------------

def _read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def _parse_kb(text, key):
    if text is None:
        return None
    for line in text.splitlines():
        if line.startswith(key + ":"):
            parts = line.split()
            try:
                return int(parts[1]) * 1024
            except (IndexError, ValueError):
                return None
    return None


def read_process(proc_root, pid):
    """One process observation, or None if the process is gone."""
    base = os.path.join(proc_root, str(pid))
    status = _read_text(os.path.join(base, "status"))
    if status is None:
        return None
    stat = _read_text(os.path.join(base, "stat"))
    ppid = None
    comm = None
    if stat is not None:
        # comm is parenthesised and may contain spaces/parens: split on last ')'
        try:
            lparen = stat.index("(")
            rparen = stat.rindex(")")
            comm = stat[lparen + 1:rparen]
            ppid = int(stat[rparen + 2:].split()[1])
        except (ValueError, IndexError):
            pass
    name = None
    for line in status.splitlines():
        if line.startswith("Name:"):
            name = line.split(":", 1)[1].strip()
            break
    cmdline_raw = _read_text(os.path.join(base, "cmdline"))
    cmdline = None
    if cmdline_raw:
        cmdline = cmdline_raw.replace("\x00", " ").strip() or None
    obs = {
        "pid": pid,
        "ppid": ppid,
        "comm": comm or name,
        "cmdline": cmdline,
        "rss_bytes": _parse_kb(status, "VmRSS"),
        "rss_is_estimate": True,
        "rss_source": "/proc/<pid>/status VmRSS",
        "drm_clients": read_fdinfo_clients(base),
    }
    return obs


def read_fdinfo_clients(proc_pid_dir):
    """Per-client DRM totals the driver itself attributes to this process.

    fdinfo entries are deduped by drm-client-id (several fds can name the
    same client; summing them would double-count). Values keep the
    driver's own key names, converted KiB -> bytes where the unit is KiB.
    Returns a bounded list (at most 8 clients).
    """
    fdinfo_dir = os.path.join(proc_pid_dir, "fdinfo")
    try:
        names = sorted(os.listdir(fdinfo_dir))
    except OSError:
        return []
    clients = {}
    for name in names:
        text = _read_text(os.path.join(fdinfo_dir, name))
        if not text or "drm-client-id" not in text:
            continue
        fields = {}
        for line in text.splitlines():
            if ":" not in line:
                continue
            key, _, rest = line.partition(":")
            fields[key.strip()] = rest.strip()
        client_id = fields.get("drm-client-id")
        if client_id is None or client_id in clients:
            continue
        entry = {"client_id": client_id, "source": "/proc/<pid>/fdinfo"}
        if "drm-driver" in fields:
            entry["driver"] = fields["drm-driver"]
        if "drm-pdev" in fields:
            entry["pdev"] = fields["drm-pdev"]
        for key, value in fields.items():
            if key.startswith("drm-") and key not in (
                    "drm-driver", "drm-pdev", "drm-client-id"):
                parts = value.split()
                try:
                    number = int(parts[0])
                except (IndexError, ValueError):
                    continue
                if len(parts) > 1 and parts[1] == "KiB":
                    entry[key + "_bytes"] = number * 1024
                else:
                    entry[key] = number
            elif "-alloc" in key:  # e.g. amdxdna heap counters, "3082 MiB"
                parts = value.split()
                try:
                    number = int(parts[0])
                except (IndexError, ValueError):
                    continue
                if len(parts) > 1 and parts[1] == "KiB":
                    entry[key + "_bytes"] = number * 1024
                elif len(parts) > 1 and parts[1] == "MiB":
                    entry[key + "_bytes"] = number * 1024 * 1024
        clients[client_id] = entry
        if len(clients) >= 8:
            break
    return list(clients.values())


def discover_children(proc_root, pid):
    """Direct children via /proc/<pid>/task/*/children (read-only)."""
    children = set()
    task_dir = os.path.join(proc_root, str(pid), "task")
    try:
        tids = os.listdir(task_dir)
    except OSError:
        tids = []
    for tid in tids:
        text = _read_text(os.path.join(task_dir, tid, "children"))
        if text:
            for token in text.split():
                try:
                    children.add(int(token))
                except ValueError:
                    pass
    return sorted(children)


def collect_tree(proc_root, root_pid):
    """Resident + descendants, breadth-first, hard-capped at MAX_PROCESSES."""
    order = []
    seen = set()
    queue = [root_pid]
    while queue and len(order) < MAX_PROCESSES:
        pid = queue.pop(0)
        if pid in seen:
            continue
        seen.add(pid)
        obs = read_process(proc_root, pid)
        if obs is None:
            continue
        order.append(obs)
        queue.extend(discover_children(proc_root, pid))
    return order


def discover_pid_by_port(proc_root, port):
    """PID listening on a TCP port, from /proc/net/tcp* + fd inode match."""
    port_hex = format(port, "04X")
    inodes = set()
    for name in ("tcp", "tcp6"):
        text = _read_text(os.path.join(proc_root, "net", name))
        if not text:
            continue
        for line in text.splitlines()[1:]:
            parts = line.split()
            if len(parts) > 9 and parts[3] == "0A":  # LISTEN
                if parts[1].rsplit(":", 1)[-1].upper() == port_hex:
                    inodes.add(parts[9])
    if not inodes:
        return None
    try:
        pids = [int(n) for n in os.listdir(proc_root) if n.isdigit()]
    except OSError:
        return None
    for pid in sorted(pids):
        fd_dir = os.path.join(proc_root, str(pid), "fd")
        try:
            fds = os.listdir(fd_dir)
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(os.path.join(fd_dir, fd))
            except OSError:
                continue
            if target.startswith("socket:[") and target[8:-1] in inodes:
                return pid
    return None


def discover_pid_by_cmdline(proc_root):
    """First process whose cmdline names a repo entry-point program."""
    try:
        pids = sorted(int(n) for n in os.listdir(proc_root) if n.isdigit())
    except OSError:
        return None
    for pid in pids:
        raw = _read_text(os.path.join(proc_root, str(pid), "cmdline"))
        if not raw:
            continue
        tokens = [t for t in raw.split("\x00") if t]
        basenames = [os.path.basename(t) for t in tokens]
        if any(name in ENTRY_POINT_NAMES for name in basenames):
            return pid
    return None


def _decode_hex_addr(text):
    """'0100007F:2C8A' -> ('127.0.0.1', 11402); v6 kept as raw hex."""
    addr, _, port_hex = text.rpartition(":")
    try:
        port = int(port_hex, 16)
    except ValueError:
        return None, None
    if len(addr) == 8:
        try:
            raw = bytes.fromhex(addr)
        except ValueError:
            return addr, port
        return ".".join(str(b) for b in reversed(raw)), port
    return addr, port


def read_backend_observations(proc_root, pid):
    """Established outbound TCP connections of one process.

    Consumer observations only: LISTEN sockets are not connections to a
    backend, and a connection is reported only while it is established
    in /proc/<pid>/net/tcp*. Bounded at 16 entries.
    """
    out = []
    for name in ("tcp", "tcp6"):
        text = _read_text(os.path.join(proc_root, str(pid), "net", name))
        if not text:
            continue
        for line in text.splitlines()[1:]:
            parts = line.split()
            if len(parts) < 4 or parts[3] != "01":  # 01 == ESTABLISHED
                continue
            local_ip, local_port = _decode_hex_addr(parts[1])
            remote_ip, remote_port = _decode_hex_addr(parts[2])
            if remote_port is None:
                continue
            entry = {
                "relationship": "consumer_observation",
                "pid": pid,
                "local_ip": local_ip,
                "local_port": local_port,
                "remote_ip": remote_ip,
                "remote_port": remote_port,
                "source": "/proc/<pid>/net/%s" % name,
            }
            label = WELL_KNOWN_BACKEND_PORTS.get(remote_port)
            if label:
                entry["remote_port_label"] = label
            out.append(entry)
            if len(out) >= 16:
                return out
    return out


def read_meminfo(proc_root):
    text = _read_text(os.path.join(proc_root, "meminfo"))
    if text is None:
        return {}
    out = {}
    for key in ("MemTotal", "MemAvailable"):
        value = _parse_kb(text, key)
        if value is not None:
            out[key] = value
    return out


def read_psi_memory(proc_root):
    text = _read_text(os.path.join(proc_root, "pressure", "memory"))
    if text is None:
        return {}
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        kind = parts[0]
        for token in parts[1:]:
            if "=" in token:
                key, _, value = token.partition("=")
                try:
                    out["psi_memory_%s_%s" % (kind, key)] = (
                        int(value) if key == "total" else float(value))
                except ValueError:
                    pass
    return out


def read_monotonic_ms(proc_root):
    text = _read_text(os.path.join(proc_root, "uptime"))
    if text:
        try:
            return int(float(text.split()[0]) * 1000)
        except (ValueError, IndexError):
            pass
    return None


def read_amdgpu_device_totals(sys_root):
    """Device-scope amdgpu totals. Never attributed to a process."""
    drm_dir = os.path.join(sys_root, "class", "drm")
    try:
        cards = sorted(n for n in os.listdir(drm_dir)
                       if n.startswith("card") and n[4:].isdigit())
    except OSError:
        return []
    devices = []
    for card in cards:
        dev_dir = os.path.join(drm_dir, card, "device")
        entry = {"card": card, "scope": "device_total_not_process_attributed",
                 "source": "/sys/class/drm/<card>/device/mem_info_*"}
        found = False
        for key in ("mem_info_vram_total", "mem_info_vram_used",
                    "mem_info_gtt_total", "mem_info_gtt_used",
                    "mem_info_vis_vram_total", "mem_info_vis_vram_used"):
            text = _read_text(os.path.join(dev_dir, key))
            if text is not None:
                try:
                    entry[key + "_bytes"] = int(text.strip())
                    found = True
                except ValueError:
                    pass
        if found:
            devices.append(entry)
    return devices


# --------------------------------------------------------------------------
# Status builder
# --------------------------------------------------------------------------

def build_status(pid, proc_root="/proc", sys_root="/sys"):
    tree = collect_tree(proc_root, pid)
    if not tree:
        raise LookupError("no such process: %d" % pid)
    resident = tree[0]
    children = tree[1:]
    tree_rss = sum(o["rss_bytes"] or 0 for o in tree)

    meminfo = read_meminfo(proc_root)
    psi = read_psi_memory(proc_root)
    monotonic_ms = read_monotonic_ms(proc_root)
    boot_id = _read_text(os.path.join(
        proc_root, "sys", "kernel", "random", "boot_id"))
    devices = read_amdgpu_device_totals(sys_root)

    backend_observations = []
    for obs in tree:
        backend_observations.extend(
            read_backend_observations(proc_root, obs["pid"]))
    backend_observations = backend_observations[:16]

    processes = []
    for index, obs in enumerate(tree):
        entry = {
            "pid": obs["pid"],
            "ppid": obs["ppid"],
            "role": "target" if index == 0 else "child",
            "comm": obs["comm"],
            "cmdline": obs["cmdline"],
            "resident_estimate_bytes": obs["rss_bytes"],
            "resident_estimate_is_estimate": True,
            "resident_estimate_source": obs["rss_source"],
        }
        if obs["drm_clients"]:
            entry["drm_clients"] = obs["drm_clients"]
        processes.append(entry)

    doc = {
        "schema_version": SCHEMA_VERSION,
        "producer": PRODUCER,
        # The reporter's source sequence is the host monotonic sample
        # instant: monotonically increasing across samples on one boot,
        # never a wall-clock age claim (schema 2.3).
        "source_sequence": monotonic_ms,
        "sampled_at_monotonic_ms": monotonic_ms,
        "snapshot_flags": ["approximate"],
        "owner_scope": "ollama-experiments-process-tree",
        "boot_id": boot_id.strip() if boot_id else None,
        "boot_id_source": "/proc/sys/kernel/random/boot_id",
        "resident_pid": resident["pid"],
        "resident_estimate_bytes": resident["rss_bytes"],
        "resident_estimate_is_estimate": True,
        "tree_process_count": len(tree),
        "tree_resident_estimate_bytes": tree_rss,
        "tree_resident_estimate_is_estimate": True,
        "child_count": len(children),
        "processes": processes,
        "platform_observations": {
            "host_mem_total_bytes": meminfo.get("MemTotal"),
            "host_mem_available_bytes": meminfo.get("MemAvailable"),
            "host_mem_source": "/proc/meminfo",
            **psi,
            "psi_source": "/proc/pressure/memory",
        },
        "gpu_device_observations": devices,
        "backend_observations": backend_observations,
        "refusals": [],
        "refusal_capability": "absent_no_memory_admission",
        "declared_absences": list(DECLARED_ABSENCES),
    }
    if children:
        first = children[0]
        doc["child_pid"] = first["pid"]
        doc["child_resident_estimate_bytes"] = first["rss_bytes"]
        doc["child_resident_estimate_is_estimate"] = True
    # field_count: top-level scalar fields (schema 2.1) in this document.
    doc["field_count"] = sum(
        1 for value in doc.values()
        if isinstance(value, (str, int, float, bool)) or value is None) + 1
    return doc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pid", type=int, default=None,
                        help="target PID (default: discover via --port, "
                             "then by entry-point cmdline scan)")
    parser.add_argument("--port", type=int, default=11500,
                        help="port the OMF layer listens on (default 11500)")
    parser.add_argument("--proc-root", default="/proc")
    parser.add_argument("--sys-root", default="/sys")
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args(argv)

    pid = args.pid
    if pid is None:
        pid = discover_pid_by_port(args.proc_root, args.port)
    if pid is None:
        pid = discover_pid_by_cmdline(args.proc_root)
    if pid is None:
        print("no Ollama-Experiments process found (port %d listener or "
              "entry-point cmdline)" % args.port, file=sys.stderr)
        return 2
    try:
        doc = build_status(pid, args.proc_root, args.sys_root)
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    json.dump(doc, sys.stdout, indent=2 if args.pretty else None,
              sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
