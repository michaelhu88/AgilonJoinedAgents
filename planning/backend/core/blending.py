"""
Blending Engine: R = F * X(i,j,z) + (1-F) * G(n)

This module implements the core blending logic that combines recommendations
from the structured agent X and reasoning agent G based on trust factor F.
"""
from typing import List, Dict
from collections import defaultdict
from core.models import (
    AgentRecommendation,
    ModuleRecommendation,
    Module,
    BlendedRecommendation,
    ProjectContext
)


class BlendingEngine:
    """
    Blends recommendations from multiple agents using weighted combinations

    Core formula: R = F * X(i,j,z) + (1-F) * G(n)
    where:
    - F is the trust factor (0-1)
    - X is the structured agent output
    - G is the reasoning agent output
    - R is the blended result
    """

    @staticmethod
    def weighted_average_blend(
        x_output: AgentRecommendation,
        g_output: AgentRecommendation,
        trust_factor_F: float,
        top_k: int = 5
    ) -> List[ModuleRecommendation]:
        """
        Blend recommendations using weighted average: R = F * X + (1-F) * G

        Args:
            x_output: Recommendations from structured agent X
            g_output: Recommendations from reasoning agent G
            trust_factor_F: Trust factor (0-1), where F→1 trusts X more
            top_k: Number of top recommendations to return

        Returns:
            List of blended module recommendations
        """
        # Create a mapping of module_id to blended scores
        blended_scores: Dict[str, Dict] = defaultdict(lambda: {
            "score": 0.0,
            "module": None,
            "x_reasoning": None,
            "g_reasoning": None,
            "x_score": 0.0,
            "g_score": 0.0
        })

        # Process X agent recommendations (weight = F)
        for rec in x_output.recommendations:
            module_id = rec.module.id
            blended_scores[module_id]["score"] += trust_factor_F * rec.score
            blended_scores[module_id]["x_score"] = rec.score
            blended_scores[module_id]["module"] = rec.module
            blended_scores[module_id]["x_reasoning"] = rec.reasoning

        # Process G agent recommendations (weight = 1-F)
        for rec in g_output.recommendations:
            module_id = rec.module.id
            blended_scores[module_id]["score"] += (1 - trust_factor_F) * rec.score
            blended_scores[module_id]["g_score"] = rec.score

            # If module not in X's recommendations, use G's module definition
            if blended_scores[module_id]["module"] is None:
                blended_scores[module_id]["module"] = rec.module

            blended_scores[module_id]["g_reasoning"] = rec.reasoning

        # Create blended recommendations
        blended_recommendations = []

        for module_id, data in blended_scores.items():
            # Combine reasoning from both agents
            # Clean up reasoning: remove technical prefixes and make it concise
            reasoning_parts = []

            if data["x_reasoning"]:
                # Extract just the core reasoning, remove template alignment info
                x_reason = data['x_reasoning']
                # Remove everything after "This aligns with" or "Aligns with"
                if "This aligns with" in x_reason:
                    x_reason = x_reason.split("This aligns with")[0].strip()
                elif "Aligns with" in x_reason:
                    x_reason = x_reason.split("Aligns with")[0].strip()

                # For trust_factor close to 1.0, just show X reasoning without prefix
                if trust_factor_F >= 0.9:
                    reasoning_parts.append(x_reason)
                else:
                    reasoning_parts.append(f"[X-Agent]: {x_reason}")

            if data["g_reasoning"]:
                g_reason = data['g_reasoning']
                # For trust_factor close to 0.0, just show G reasoning without prefix
                if trust_factor_F <= 0.1:
                    reasoning_parts.append(g_reason)
                else:
                    reasoning_parts.append(f"[G-Agent]: {g_reason}")

            combined_reasoning = " | ".join(reasoning_parts) if reasoning_parts else "Recommended for your business needs"

            blended_recommendations.append(ModuleRecommendation(
                module=data["module"],
                score=data["score"],
                reasoning=combined_reasoning,
                source="blended",
                metadata={
                    "x_score": data["x_score"],
                    "g_score": data["g_score"],
                    "trust_factor_F": trust_factor_F,
                    "formula": f"R = {trust_factor_F}*X + {1-trust_factor_F}*G"
                }
            ))

        # Sort by blended score (descending) and take top K
        blended_recommendations.sort(key=lambda x: x.score, reverse=True)
        top_recommendations = blended_recommendations[:top_k]

        # Normalize scores to sum to 1.0
        total_score = sum(rec.score for rec in top_recommendations)
        if total_score > 0:
            for rec in top_recommendations:
                rec.score = rec.score / total_score

        return top_recommendations

    @staticmethod
    def rank_fusion_blend(
        x_output: AgentRecommendation,
        g_output: AgentRecommendation,
        trust_factor_F: float,
        top_k: int = 5
    ) -> List[ModuleRecommendation]:
        """
        Blend using rank fusion (reciprocal rank fusion)

        This method considers the rank position of each module in both agents' outputs.

        Args:
            x_output: Recommendations from structured agent X
            g_output: Recommendations from reasoning agent G
            trust_factor_F: Trust factor for weighting X vs G
            top_k: Number of top recommendations to return

        Returns:
            List of blended module recommendations
        """
        k_constant = 60  # RRF constant

        # Create rank mappings
        x_ranks = {rec.module.id: (idx + 1) for idx, rec in enumerate(x_output.recommendations)}
        g_ranks = {rec.module.id: (idx + 1) for idx, rec in enumerate(g_output.recommendations)}

        # Get all module IDs
        all_module_ids = set(x_ranks.keys()) | set(g_ranks.keys())

        # Create module lookup
        module_lookup = {}
        for rec in x_output.recommendations + g_output.recommendations:
            if rec.module.id not in module_lookup:
                module_lookup[rec.module.id] = rec.module

        # Calculate RRF scores with trust factor weighting
        blended_scores = []

        for module_id in all_module_ids:
            x_rank = x_ranks.get(module_id, float('inf'))
            g_rank = g_ranks.get(module_id, float('inf'))

            # RRF formula with trust factor
            x_rrf = 1.0 / (k_constant + x_rank) if x_rank != float('inf') else 0
            g_rrf = 1.0 / (k_constant + g_rank) if g_rank != float('inf') else 0

            # Apply trust factor: R = F * X_rrf + (1-F) * G_rrf
            blended_score = trust_factor_F * x_rrf + (1 - trust_factor_F) * g_rrf

            blended_scores.append({
                "module": module_lookup[module_id],
                "score": blended_score,
                "x_rank": x_rank if x_rank != float('inf') else None,
                "g_rank": g_rank if g_rank != float('inf') else None
            })

        # Sort by blended score and take top K
        blended_scores.sort(key=lambda x: x["score"], reverse=True)
        top_scores = blended_scores[:top_k]

        # Create recommendations
        recommendations = []
        for data in top_scores:
            reasoning = f"Blended ranking: "
            if data["x_rank"]:
                reasoning += f"X-Agent rank #{data['x_rank']} "
            if data["g_rank"]:
                reasoning += f"G-Agent rank #{data['g_rank']}"

            recommendations.append(ModuleRecommendation(
                module=data["module"],
                score=data["score"],
                reasoning=reasoning,
                source="blended_rrf",
                metadata={
                    "x_rank": data["x_rank"],
                    "g_rank": data["g_rank"],
                    "trust_factor_F": trust_factor_F,
                    "method": "reciprocal_rank_fusion"
                }
            ))

        # Normalize scores
        total_score = sum(rec.score for rec in recommendations)
        if total_score > 0:
            for rec in recommendations:
                rec.score = rec.score / total_score

        return recommendations

    @classmethod
    def blend(
        cls,
        x_output: AgentRecommendation,
        g_output: AgentRecommendation,
        trust_factor_F: float,
        project_context: ProjectContext,
        top_k: int = 5,
        method: str = "weighted_average"
    ) -> BlendedRecommendation:
        """
        Main blending function that orchestrates the blending process

        Args:
            x_output: Output from X(i,j,z) structured agent
            g_output: Output from G(n) reasoning agent
            trust_factor_F: Trust factor (0-1)
            project_context: Project context information
            top_k: Number of top recommendations to return
            method: Blending method ("weighted_average" or "rank_fusion")

        Returns:
            BlendedRecommendation with combined results
        """
        # Choose blending method
        if method == "rank_fusion":
            recommendations = cls.rank_fusion_blend(x_output, g_output, trust_factor_F, top_k)
        else:  # default to weighted_average
            recommendations = cls.weighted_average_blend(x_output, g_output, trust_factor_F, top_k)

        # Create the blended recommendation object
        return BlendedRecommendation(
            project_context=project_context,
            recommendations=recommendations,
            trust_factor_F=trust_factor_F,
            x_agent_output=x_output,
            g_agent_output=g_output,
            blending_method=method,
            total_recommendations=len(recommendations),
            metadata={
                "formula": f"R = {trust_factor_F} * X + {1-trust_factor_F} * G",
                "x_confidence": x_output.confidence,
                "g_confidence": g_output.confidence,
                "x_method": x_output.metadata.get("method"),
                "g_method": g_output.metadata.get("method")
            }
        )
