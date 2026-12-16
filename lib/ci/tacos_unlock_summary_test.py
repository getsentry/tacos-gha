#!/usr/bin/env py.test
from __future__ import annotations

from lib.byte_budget import ByteBudget
from lib.types import ExitCode

from .tacos_summary import SliceSummary
from .tacos_unlock_summary import tacos_unlock_summary


def gen_slice(
    name: str, console_log: tuple[str, ...], returncode: ExitCode = 0
) -> SliceSummary:
    return SliceSummary(
        name,
        tf_log=(),
        console_log=console_log,
        tacos_verb="unlock",
        explanation="",
        returncode=returncode,
        url=f"about:{name}",
    )


def no_lock_slice(name: str) -> SliceSummary:
    return gen_slice(
        name, ("$ sudo-gcp tf-lock-release", "tf-lock-release: success: no lock held: .")
    )


def released_slice(name: str) -> SliceSummary:
    return gen_slice(
        name,
        (
            "$ sudo-gcp tf-lock-release",
            "tf-lock-release: success: .(user@1.ops.getsentry.github.invalid)",
        ),
    )


def failed_slice(name: str) -> SliceSummary:
    return gen_slice(
        name,
        ("$ sudo-gcp tf-lock-release", "tf-lock-release: failure: not someone"),
        returncode=3,
    )


def summarize(*slices: SliceSummary) -> str:
    return "\n".join(
        tacos_unlock_summary(slices, ByteBudget(9999), "getsentry/ops", 1)
    )


class DescribeTacosUnlockSummary:
    def it_is_empty_when_no_slice_held_a_lock(self) -> None:
        assert summarize(no_lock_slice("a"), no_lock_slice("b")) == ""

    def it_lists_only_released_slices(self) -> None:
        result = summarize(no_lock_slice("a"), released_slice("b"))

        assert "TACOS unlocked 1 terraform slices:" in result
        assert "* 1 slices successfully unlocked" in result
        assert "b <!--" in result
        assert "a <!--" not in result

    def it_reports_failures_even_with_no_releases(self) -> None:
        result = summarize(no_lock_slice("a"), failed_slice("b"))

        assert "* 1 slices failed to unlock" in result
        assert "## Errors" in result
        assert "a <!--" not in result
