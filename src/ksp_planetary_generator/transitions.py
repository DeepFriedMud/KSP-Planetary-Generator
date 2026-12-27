"""Radius-aware visual transition distances based on the stock Duna template."""

import math
from dataclasses import dataclass

DUNA_RADIUS_KSP_M = 320_000.0
DUNA_SCALED_FADE_START_KSP_M = 30_000.0
DUNA_SCALED_FADE_END_KSP_M = 100_000.0
DUNA_PQS_FADE_START_KSP_M = 50_000.0
DUNA_PQS_FADE_END_KSP_M = 110_000.0
DUNA_PQS_DEACTIVATE_ALTITUDE_KSP_M = 120_000.0
MUN_RADIUS_KSP_M = 200_000.0
MUN_SCALED_FADE_START_KSP_M = 55_000.0
MUN_SCALED_FADE_END_KSP_M = 60_000.0
MUN_PQS_FADE_START_KSP_M = 60_000.0
MUN_PQS_FADE_END_KSP_M = 120_000.0
MUN_PQS_DEACTIVATE_ALTITUDE_KSP_M = 120_750.0


@dataclass(frozen=True)
class TransitionDistances:
    scaled_fade_start_ksp_m: float
    scaled_fade_end_ksp_m: float
    pqs_fade_start_ksp_m: float
    pqs_fade_end_ksp_m: float
    pqs_deactivate_altitude_ksp_m: float


def transition_distances_for_radius(radius_ksp_m: float) -> TransitionDistances:
    """Scale Duna's transition altitude bands by generated/Duna exported radius."""
    if not math.isfinite(radius_ksp_m) or radius_ksp_m <= 0:
        raise ValueError("KSP radius must be finite and positive.")

    scale_factor = radius_ksp_m / DUNA_RADIUS_KSP_M
    return TransitionDistances(
        scaled_fade_start_ksp_m=DUNA_SCALED_FADE_START_KSP_M * scale_factor,
        scaled_fade_end_ksp_m=DUNA_SCALED_FADE_END_KSP_M * scale_factor,
        pqs_fade_start_ksp_m=DUNA_PQS_FADE_START_KSP_M * scale_factor,
        pqs_fade_end_ksp_m=DUNA_PQS_FADE_END_KSP_M * scale_factor,
        pqs_deactivate_altitude_ksp_m=DUNA_PQS_DEACTIVATE_ALTITUDE_KSP_M * scale_factor,
    )


def moon_transition_distances_for_radius(radius_ksp_m: float) -> TransitionDistances:
    """Scale Mun's visual transition altitude bands for a generated moon."""
    if not math.isfinite(radius_ksp_m) or radius_ksp_m <= 0:
        raise ValueError("KSP radius must be finite and positive.")

    scale_factor = radius_ksp_m / MUN_RADIUS_KSP_M
    return TransitionDistances(
        scaled_fade_start_ksp_m=MUN_SCALED_FADE_START_KSP_M * scale_factor,
        scaled_fade_end_ksp_m=MUN_SCALED_FADE_END_KSP_M * scale_factor,
        pqs_fade_start_ksp_m=MUN_PQS_FADE_START_KSP_M * scale_factor,
        pqs_fade_end_ksp_m=MUN_PQS_FADE_END_KSP_M * scale_factor,
        pqs_deactivate_altitude_ksp_m=MUN_PQS_DEACTIVATE_ALTITUDE_KSP_M * scale_factor,
    )
