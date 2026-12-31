"""Synthetic specification probes, not a production implementation or AI evaluation.

Fixture inputs include reviewer judgments and deliberately incomplete RFP cases.
The checks expose contract consequences and gaps; they cannot establish semantic
completeness, actual Dagu execution, authorization, persistence, or estimate quality.
Run with: python3 -m unittest discover -s tests -p 'test_*.py' -v
"""
import ast
import copy
import json
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "wp_rfp_scenarios.json"
REPLAY = ROOT / "specifications" / "RFP-Acceptance-Replay.py"
FIXTURES = json.loads(FIXTURE.read_text())
CASES = {case["id"]: case for case in FIXTURES["cases"]}
FLOW_CASES = json.loads((ROOT / "fixtures" / "flow_rfp_scenarios.json").read_text())["cases"]


def audit(case):
    """Check explicit links/statuses only, never infer what the RFP really means."""
    issues = set()
    wps = {wp["id"]: wp for wp in case["wps"]}
    component_ids = {component["id"] for component in case["components"]}
    for component in case["components"]:
        if not any(component["id"] in wp["components"] for wp in wps.values()):
            issues.add(f"solution_without_wp:{component['id']}")
    covered = {req for wp in wps.values() for req in wp["requirements"]}
    non_delivery = set(case.get("non_delivery_requirements", []))
    for req in set(case["requirements"]) - non_delivery:
        if req not in covered:
            issues.add(f"uncovered_requirement:{req}")
    for wp in wps.values():
        if not set(wp["components"]) <= component_ids:
            issues.add(f"unknown_component:{wp['id']}")
        if not wp.get("deliverable"):
            issues.add(f"unknown_deliverable:{wp['id']}")
        if wp["origin"] == "requested" and not wp["requirements"]:
            issues.add(f"unjustified_requested_work:{wp['id']}")
        if wp["origin"] == "responder_proposed":
            if not wp.get("rationale"):
                issues.add(f"unexplained_proposed_work:{wp['id']}")
            if wp.get("review") != "approved":
                issues.add(f"proposed_work_pending:{wp['id']}")
        if wp.get("estimate_days") is None and "capacity" not in wp:
            issues.add(f"unknown_estimate:{wp['id']}")
    for answer in case["answers"]:
        for wp_id in answer["wp_refs"]:
            if wp_id not in wps:
                issues.add(f"unknown_wp:{wp_id}")
        linked_requirements = {req for wp_id in answer["wp_refs"] if wp_id in wps
                               for req in wps[wp_id]["requirements"]}
        for req in case["questions"][answer["question"]]:
            if req in non_delivery and not answer.get("evidence_refs"):
                issues.add(f"missing_factual_evidence:{answer['question']}:{req}")
            elif req not in non_delivery and req not in linked_requirements:
                issues.add(f"answer_missing_work:{answer['question']}:{req}")
    for item in case.get("manual_handoff", []):
        if item["question"] not in case["questions"]:
            issues.add(f"unknown_manual_question:{item['question']}")
        if not item.get("source_ref") or not item.get("client_output_position"):
            issues.add(f"incomplete_manual_handoff:{item['question']}")
        if any(answer["question"] == item["question"] for answer in case["answers"]):
            issues.add(f"manual_question_answered:{item['question']}")
    if case.get("capacity_relationship") == "unresolved":
        issues.add("unresolved_capacity_relationship")
    total = None if issues else sum((Decimal(wp["estimate_days"]) for wp in wps.values()
                                     if wp.get("estimate_days") is not None), Decimal(0))
    return {"issues": sorted(issues), "unique_effort_days": str(total) if total is not None else None}


def capacity_amount(capacity):
    """Illustrative paid-capacity basis, not productive effort or a contract price."""
    days = Decimal(capacity["fte"]) * Decimal(capacity["paid_working_days_per_fte"])
    return days, days * Decimal(capacity["day_rate"])


def affected(graph, changed):
    """Follow explicitly supplied dependency edges, not discovered relevance."""
    pending = list(graph.get(changed, []))
    seen = set()
    while pending:
        current = pending.pop()
        if current not in seen:
            seen.add(current)
            pending.extend(graph.get(current, []))
    return sorted(seen)


def apply_proposal(current, proposal, decision, graph):
    """Minimal reference transition; caller supplies the human decision."""
    if decision != "approved":
        return copy.deepcopy(current), []
    if proposal["id"] != current["id"] or proposal["revision"] != current["revision"] + 1:
        raise ValueError("incompatible proposal base")
    return copy.deepcopy(proposal), affected(graph, current["id"])


def finish_weeks(work_packages):
    """Known finish-to-start durations; no capacity or calendar inference."""
    pending = {wp["id"]: wp for wp in work_packages}
    finish = {}
    while pending:
        ready = [wp for wp in pending.values() if all(dep in finish for dep in wp["depends"])]
        if not ready:
            return None
        for wp in ready:
            finish[wp["id"]] = max((finish[d] for d in wp["depends"]), default=0) + wp["weeks"]
            del pending[wp["id"]]
    return max(finish.values(), default=0)


def compare_team(demand, assignments, weeks):
    """Compare supplied role allocations; no named people or automatic team choice."""
    capacity = {}
    for row in assignments:
        for week in range(row["start_week"], row["end_week"] + 1):
            key = (row["role"], week)
            capacity[key] = capacity.get(key, Decimal(0)) + Decimal(row["fte"])
    gaps = []
    for row in demand:
        missing = Decimal(row["fte"]) - capacity.get((row["role"], row["week"]), Decimal(0))
        if missing > 0:
            gaps.append(f"{row['role']}:{row['week']}:{missing}")
    roles = {role for role, _ in capacity}
    changes = sum(capacity.get((role, week), Decimal(0)) != capacity.get((role, week - 1), Decimal(0))
                  for role in roles for week in range(2, weeks + 1))
    return {"gaps": sorted(gaps), "changes": changes, "fte_weeks": str(sum(capacity.values(), Decimal(0)))}


def inventory_annotations_missing(annotations, inventory):
    """Compare supplied synthetic labels; this is not semantic evaluation."""
    entries = {item["id"]: item for item in inventory}
    gaps = []
    for source in annotations:
        item = entries.get(source["id"])
        if item is None:
            gaps.append(f"missing:{source['id']}")
            continue
        if item.get("revision") != source["revision"] or item.get("source_ref") != source["source_ref"]:
            gaps.append(f"source_or_revision:{source['id']}")
        for field, value in source["material"].items():
            if item.get("material", {}).get(field) != value:
                gaps.append(f"material:{source['id']}:{field}")
    return sorted(gaps)


def planning_batch_gaps(inventory, batches, reconciled, mandatory_refs, budget):
    """Check explicit IDs and supplied token estimates, not model reasoning."""
    entries = {item["id"]: item for item in inventory}
    processed = set()
    issues = set()
    for batch in batches:
        refs = set(batch["context_refs"])
        processed.update(batch["processed"])
        for ref in (refs | set(batch["processed"])) - entries.keys():
            issues.add(f"unknown_ref:{batch['id']}:{ref}")
        for ref in set(batch["processed"]) - refs:
            issues.add(f"processed_without_input:{batch['id']}:{ref}")
        for ref in set(mandatory_refs) - refs:
            issues.add(f"missing_cross_cutting:{batch['id']}:{ref}")
        if sum(entries[ref]["estimated_tokens"] for ref in refs if ref in entries) > budget:
            issues.add(f"budget_exceeded:{batch['id']}")
    for ref in entries.keys() - processed:
        issues.add(f"not_processed:{ref}")
    for ref in entries.keys() - set(reconciled):
        issues.add(f"not_reconciled:{ref}")
    return sorted(issues)


def boundary_findings(case):
    """Check declared links and supplied review findings, not semantic/legal sufficiency."""
    assumptions = {item["id"]: item for item in case["assumptions"]}
    issues = set()
    for dimension in case["dimensions"]:
        refs = dimension["assumption_refs"]
        if not refs:
            issues.add(f"unbounded_dimension:{dimension['id']}")
        for ref in refs:
            if ref not in assumptions:
                issues.add(f"unknown_assumption:{dimension['id']}:{ref}")
            elif not assumptions[ref].get("bound"):
                issues.add(f"unbounded_dimension:{dimension['id']}")
    for ref, assumption in assumptions.items():
        if assumption["client_treatment"] == "candidate_offer_boundary" and ref not in case["exposed_in_response"]:
            issues.add(f"boundary_not_exposed:{ref}")
    for ref in case["client_prohibited_assumptions"]:
        issues.add(f"client_terms_conflict:{ref}")
    for ref in case["reviewer_found_contradictions"]:
        issues.add(f"answer_conflict:{ref}")
    if not case["defect_correction_included"]:
        issues.add("defect_correction_review_required")
    if case["estimate"]["complete"] and any(issue.startswith(("unbounded_dimension:", "unknown_assumption:")) for issue in issues):
        issues.add("unsupported_complete_estimate")
    return sorted(issues)


def feedback_context(case):
    """Prepare an illustrative pinned selection; relevance is supplied, not inferred."""
    if not case["impact_known"] or not case["budget_allows_mandatory"]:
        return {"status": "expand_or_escalate"}
    current = case["current_plan"]["wp_revisions"]
    return {
        "status": "prepared",
        "task": copy.deepcopy(case["task"]),
        "feedback": copy.deepcopy(case["feedback"]),
        "solution_ref": case["current_solution_ref"],
        "current_wp_refs": [f"{wp}@{current[wp]}" for wp in case["selected_wp_ids"]],
        "mandatory_constraints": list(case["mandatory_constraints"]),
    }


def apply_plan_proposal(plan, proposal, approved):
    """Reference merge: explicit human approval and exact current WP base required."""
    current = plan["wp_revisions"][proposal["wp_id"]]
    if current != proposal["base_revision"]:
        return "rebind_required", copy.deepcopy(plan)
    if not approved:
        return "review_required", copy.deepcopy(plan)
    updated = copy.deepcopy(plan)
    updated["wp_revisions"][proposal["wp_id"]] = proposal["new_revision"]
    return "proposed_revision_applied", updated


def learning_diagnosis_context(case):
    """Reference input gate only; output is not an actual learning proposal."""
    required = ("feedback_ref", "failed_task_ref", "binding_ref", "manifest_ref", "failed_output_ref", "target_base_ref")
    missing = [field for field in required if not case.get(field)]
    if missing:
        return {"status": "blocked", "missing": missing}
    return {
        "status": "ready_to_diagnose",
        "feedback_ref": case["feedback_ref"],
        "accepted_correction_ref": case.get("accepted_correction_ref"),
        "available_validation_ref": case.get("available_validation_ref"),
        "activation_authorised": False,
    }


def reviewer_feedback_context(case):
    """A supplied request selects the existing reviewer; no implicit dispatch."""
    if not case["requested"]:
        return {"status": "not_invoked"}
    return {
        "status": "context_prepared",
        "task": case["task"],
        "feedback_ref": case["feedback_ref"],
        "candidate_ref": case["candidate_ref"],
        "original_evidence_refs": list(case["original_evidence_refs"]),
        "prior_verdict_ref": case["prior_verdict_ref"],
        "feedback_is_approval": False,
    }


def review_outcome(draft, current_candidate):
    """Illustrate stale refusal and partial disposition; no human identity checks."""
    if draft["candidate"] != current_candidate:
        return "stale"
    if all(item["disposition"] in {"accepted", "not_applicable"} for item in draft["items"]):
        return "complete"
    return "partial"


def reference_readiness(case):
    """Derive actions from supplied synthetic annotations, not semantic discovery or Dagu state."""
    tier1 = [u for u in case["units"] if u["tier"] == "tier1"]
    tier2 = [u for u in case["units"] if u["tier"] == "tier2"]
    first_pass = (set(case["identified_requirements"]) <= set(case["processed_requirements"])
                  and case["plan_approved"] and case["assessment_allows"])
    start = bool(tier1) and first_pass
    done = (all(u["state"] == "reviewed" for u in tier1)
            and not case["blocking_finding"] and case["basis_current"])
    actions = []
    if tier1 and not first_pass:
        actions.append("complete_initial_plan")
    elif tier1 and not done:
        if case["blocking_finding"] or not case["basis_current"]:
            actions.append("resolve_planning_basis")
        else:
            actions.extend("answer:" + u["id"] for u in tier1 if u["state"] == "pending")
    if first_pass and done and case["scenario_needed"]:
        if case["schedule"] == "missing":
            if case["schedule_inputs"] == "ready":
                actions.append("plan_delivery")
            elif case["schedule_inputs"] == "conditional":
                actions.append("plan_conditional_delivery")
        elif case["schedule"] == "current" and case["rate"] == "ready" and case["price"] == "missing":
            actions.append("calculate_price")
        for u in tier2:
            if u["state"] == "pending" and all(case[dep] == "current" for dep in u["requires"]):
                actions.append("answer:" + u["id"])
    if not tier1 and not tier2 and not case["scenario_needed"]:
        actions.extend("manual_handoff:" + u["id"] for u in case["units"] if u["tier"] == "manual")
    return {"tier1_start": start, "tier1_done": done, "next_actions": sorted(actions)}


def reference_answer_review(candidate_ref, finding, previous_finding=None):
    """Route supplied review judgments, never assess severity or semantic equivalence."""
    if finding["candidate_ref"] != candidate_ref:
        return "stale_review"
    if finding["severity"] == "uncertain" or finding.get("recurrence") == "uncertain":
        return "human_escalation"
    if finding["severity"] in {"none", "minor"}:
        return "human_review"
    if finding["scope"] != "answer_only":
        return "human_rethink_decision"
    if previous_finding and finding["issue_id"] == previous_finding["issue_id"]:
        return "human_escalation"
    return "revise_answer_then_review"


def reference_intake_review(candidate_ref, finding):
    """Route pre-labelled source-review findings; no discovery or actual model call."""
    if finding["candidate_ref"] != candidate_ref:
        return "stale_review"
    if finding["severity"] == "uncertain":
        return "human_escalation"
    if finding["severity"] in {"serious", "critical"}:
        return "revise_intake_then_review_full_batch"
    return "human_review"


def reference_answer_gate(candidate_ref, structural_ok, review, human_decision):
    """Check explicit gate evidence, not the quality of an AI or human review."""
    if not structural_ok:
        return "structural_repair"
    if review is None:
        return "ai09_review_required"
    route = reference_answer_review(candidate_ref, review)
    if route != "human_review":
        return route
    return "accepted" if human_decision == "approved" else "human_review_required"


def reference_rethink(decision, candidate_decision):
    """Keep human rethink authority distinct from approval of AI-05's proposal."""
    if decision != "authorised":
        return {"dispatch": None, "effective_change": False}
    return {"dispatch": "AI-05", "effective_change": candidate_decision == "approved"}


def answer_authority_violations(answer):
    """Check explicit forbidden fields, not whether prose secretly changes a WP."""
    return sorted(field for field in ("wp_candidates", "new_effort_days", "revised_wp_scope")
                  if field in answer)


def historical_check_route():
    """Load only the pure routing function; do not execute the replay or mutate fixtures."""
    module = ast.parse(REPLAY.read_text(), filename=str(REPLAY))
    fn = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "check_route")
    namespace = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(REPLAY), "exec"), namespace)
    return namespace["check_route"]


class RfpShapes(unittest.TestCase):
    def test_explicit_scenarios_and_independent_expected_findings(self):
        for case in CASES.values():
            with self.subTest(case=case["id"]):
                result = audit(case)
                self.assertEqual(result["issues"], case["expected"]["issues"])
                if "unique_effort_days" in case["expected"]:
                    self.assertEqual(result["unique_effort_days"], case["expected"]["unique_effort_days"])

    def test_shared_wp_is_counted_once_not_per_answer(self):
        case = CASES["defined_implementation"]
        self.assertEqual(len(case["answers"]), 2)
        self.assertEqual(audit(case)["unique_effort_days"], "30")
        more_answers = copy.deepcopy(case)
        more_answers["answers"].append({"question": "Q-INT", "wp_refs": ["WP-INT"]})
        self.assertEqual(audit(more_answers)["unique_effort_days"], "30")

    def test_unknown_implementation_effort_is_not_zero_or_a_complete_total(self):
        case = CASES["discovery_led"]
        result = audit(case)
        self.assertIn("unknown_estimate:WP-IMPL", result["issues"])
        self.assertIsNone(result["unique_effort_days"])

    def test_requested_team_paid_capacity_not_implied_delivery_outcome(self):
        case = CASES["team_capacity"]
        self.assertEqual(len(case["wps"]), 1)
        self.assertEqual(case["components"], [])
        self.assertNotIn("availability", case["wps"][0]["capacity"])
        days, amount = capacity_amount(case["wps"][0]["capacity"])
        self.assertEqual(str(days), case["expected"]["capacity_paid_days"])
        self.assertEqual(str(amount), case["expected"]["capacity_amount"])

    def test_paid_and_productive_days_cannot_be_interchanged_for_fte(self):
        case = FIXTURES["billability_case"]  # Mixed-bid comparison, not pure staff augmentation.
        paid_days = Decimal(case["fte"]) * Decimal(case["contracted_working_days_per_fte"])
        productivity = Decimal(case["availability"])
        productive_days = paid_days * productivity
        denominator = Decimal(case["contracted_working_days_per_fte"]) * productivity
        self.assertEqual(productive_days / denominator, Decimal("2"))
        self.assertEqual(paid_days / denominator, Decimal("2.5"))

    def test_billability_is_full_contracted_time_not_productive_capacity(self):
        case = FIXTURES["billability_case"]
        billable = Decimal(case["fte"]) * Decimal(case["contracted_working_days_per_fte"])
        productive = billable * Decimal(case["availability"])
        shortfall = Decimal(case["outcome_productive_days"]) - productive
        bill = billable * Decimal(case["client_rate_per_contracted_day"])
        self.assertEqual(str(billable), case["expected"]["billable_person_days"])
        self.assertEqual(str(productive), case["expected"]["productive_capacity_person_days"])
        self.assertEqual(str(shortfall), case["expected"]["productive_shortfall_person_days"])
        self.assertEqual(str(bill), case["expected"]["client_bill"])
        self.assertNotEqual(bill, productive * Decimal(case["client_rate_per_contracted_day"]))

    def test_outcome_effort_converts_to_contracted_time_once(self):
        case = FIXTURES["outcome_conversion_case"]
        contracted = Decimal(case["productive_effort_days"]) / Decimal(case["availability"])
        self.assertEqual(str(contracted), case["expected_contracted_days"])

    def test_mixed_team_and_outcome_cannot_be_summed_when_relationship_unknown(self):
        case = copy.deepcopy(CASES["mixed_outcome_and_team"])
        result = audit(case)
        self.assertIn("unresolved_capacity_relationship", result["issues"])
        self.assertIsNone(result["unique_effort_days"])
        # An approved separate-work assumption resolves the bid basis, not the client's intent.
        case["capacity_relationship"] = "separate_work_assumed"
        case["relationship_assumption"] = {"status": "approved", "client_position": "unknown"}
        self.assertNotIn("unresolved_capacity_relationship", audit(case)["issues"])
        self.assertEqual(audit(case)["unique_effort_days"], "100")  # outcome effort, not team billable days
        self.assertEqual(case["relationship_assumption"]["client_position"], "unknown")

    def test_proposed_enabling_work_requires_rationale_and_review(self):
        case = copy.deepcopy(CASES["responder_enabling_work"])
        self.assertIn("proposed_work_pending:WP-PLATFORM", audit(case)["issues"])
        platform = next(wp for wp in case["wps"] if wp["id"] == "WP-PLATFORM")
        platform["review"] = "approved"
        self.assertEqual(audit(case)["unique_effort_days"], "30")
        platform.pop("rationale")
        self.assertIn("unexplained_proposed_work:WP-PLATFORM", audit(case)["issues"])

    def test_initial_omission_revises_wp_and_replaces_old_estimate(self):
        case = copy.deepcopy(CASES["known_requirement_initial_omission"])
        before = audit(case)
        self.assertEqual(before["issues"], case["expected"]["issues"])
        self.assertIsNone(before["unique_effort_days"])
        case["wps"] = [case["approved_revision"]]
        self.assertEqual(audit(case), case["after_expected"])
        self.assertNotEqual(audit(case)["unique_effort_days"], "68")

    def test_false_coverage_link_needs_independent_semantic_review(self):
        case = copy.deepcopy(CASES["known_requirement_initial_omission"])
        control = case["semantic_review_control"]
        case["wps"][0]["requirements"].append(control["incorrect_claimed_requirement"])
        self.assertEqual(case["wps"][0]["deliverable"], control["incorrect_wp_deliverable"])
        self.assertEqual(audit(case)["issues"], [])  # Links alone cannot judge the work.
        self.assertEqual(control["reviewer_decision"], "coverage_missing")
        self.assertTrue(control["reviewer_finding"])

    def test_remove_wp_exposes_missing_solution_and_requirement(self):
        case = copy.deepcopy(CASES["defined_implementation"])
        case["wps"] = []
        result = audit(case)
        self.assertIn("solution_without_wp:SOL-INT", result["issues"])
        self.assertIn("uncovered_requirement:REQ-INT", result["issues"])
        self.assertIsNone(result["unique_effort_days"])

    def test_credential_only_question_is_handed_off_without_answer_or_wp(self):
        case = copy.deepcopy(CASES["factual_no_work"])
        self.assertEqual(audit(case)["issues"], [])
        self.assertEqual(case["answers"], [])
        self.assertEqual(case["wps"], [])
        self.assertEqual(case["manual_handoff"][0]["source_ref"], "RFP-CERT:p1")
        case["manual_handoff"][0]["client_output_position"] = None
        self.assertIn("incomplete_manual_handoff:Q-CERT", audit(case)["issues"])
        case["answers"].append({"question": "Q-CERT", "wp_refs": [], "evidence_refs": ["CERT-01"]})
        self.assertIn("manual_question_answered:Q-CERT", audit(case)["issues"])

    def test_requested_label_does_not_make_unlinked_work_a_client_request(self):
        case = copy.deepcopy(CASES["responder_enabling_work"])
        platform = next(wp for wp in case["wps"] if wp["id"] == "WP-PLATFORM")
        platform["origin"] = "requested"
        self.assertIn("unjustified_requested_work:WP-PLATFORM", audit(case)["issues"])

    def test_approved_change_impacts_consumers_and_not_unrelated_answer(self):
        case = FIXTURES["change_case"]
        base = copy.deepcopy(case["base_wp"])
        pending = copy.deepcopy(case["proposal"])
        self.assertEqual(str(base["days"]), case["expected_old_total"])
        self.assertEqual(pending["status"], "pending_review")
        unchanged, no_impacts = apply_proposal(base, pending, "pending", case["dependencies"])
        self.assertEqual(unchanged, base)
        self.assertEqual(no_impacts, [])
        revised, impacts = apply_proposal(base, pending, "approved", case["dependencies"])
        self.assertEqual(impacts, case["expected_affected"])
        self.assertTrue(set(case["unrelated"]).isdisjoint(impacts))
        self.assertEqual(revised["days"], case["expected_new_total"])
        with self.assertRaises(ValueError):
            apply_proposal(revised, pending, "approved", case["dependencies"])

    def test_deadline_conflict_is_visible_and_pending_alternative_is_not_baseline(self):
        case = FIXTURES["deadline_case"]
        result = finish_weeks(case["work_packages"])
        self.assertEqual(result, case["expected_weeks"])
        self.assertEqual(result > case["requested_weeks"], case["expected_deadline_breach"])
        self.assertEqual(case["alternative_status"], "pending_review")
        self.assertNotEqual(result, case["proposed_alternative_weeks"])

    def test_delivery_cycle_does_not_produce_a_valid_schedule(self):
        case = copy.deepcopy(FIXTURES["deadline_case"])
        case["work_packages"][0]["depends"] = ["WP-BUILD"]
        self.assertIsNone(finish_weeks(case["work_packages"]))

    def test_team_formation_exposes_continuity_cost_and_skill_tradeoffs(self):
        case = FIXTURES["team_formation_case"]
        for option in case["alternatives"]:
            with self.subTest(alternative=option["id"]):
                result = compare_team(case["demand"], option["assignments"], case["weeks"])
                self.assertEqual(result["gaps"], option["expected_gaps"])
                self.assertEqual(result["changes"], option["expected_changes"])
                self.assertEqual(result["fte_weeks"], option["expected_fte_weeks"])
        self.assertEqual(case["decision"], "human_review_required")

    def test_independent_annotation_exposes_unclassified_material_omission(self):
        case = FIXTURES["missing_evidence_case"]
        missed = sorted(set(case["annotated_relevant"]) - set(case["selected"]))
        self.assertEqual(missed, case["expected_missing"])
        self.assertEqual(missed, case["unclassified"])

    def test_partial_review_is_not_complete_answer_acceptance(self):
        case = FIXTURES["review_case"]
        items = {item["aspect"]: item["disposition"] for item in case["items"]}
        self.assertEqual(items["narrative"], "accepted")
        self.assertEqual(items["assumption"], "changes_requested")
        self.assertEqual(items["estimate"], "pending")
        self.assertEqual(all(v in {"accepted", "not_applicable"} for v in items.values()), case["expected_complete"])
        self.assertEqual(review_outcome(case, case["candidate"]), "partial")

    def test_review_draft_is_stale_after_candidate_changes(self):
        case = FIXTURES["review_case"]
        self.assertEqual(review_outcome(case, "CANDIDATE-2"), "stale")


class CurrentContractControls(unittest.TestCase):
    def test_unreviewed_candidate_requires_check_even_without_explicit_trigger(self):
        route = historical_check_route()
        self.assertEqual(route({"baseline": "candidate", "trigger": False}), "check_required")

    def test_missing_and_reviewed_baseline_controls(self):
        route = historical_check_route()
        self.assertEqual(route({"baseline": "missing", "trigger": False}), "baseline_required")
        self.assertEqual(route({"baseline": "reviewed", "trigger": False}), "baseline_reuse")


class RequirementInventoryControls(unittest.TestCase):
    def setUp(self):
        self.case = copy.deepcopy(FIXTURES["inventory_case"])

    def test_inventory_preserves_independently_annotated_material_labels_and_sources(self):
        case = self.case
        self.assertEqual(inventory_annotations_missing(case["reviewed_source_annotations"], case["inventory"]), [])
        entry = next(item for item in case["inventory"] if item["id"] == "REQ-HIST")
        del entry["material"]["exception"]
        self.assertIn("material:REQ-HIST:exception", inventory_annotations_missing(case["reviewed_source_annotations"], case["inventory"]))

    def test_two_bounded_batches_cover_identified_requirements_and_cross_cutting_clause(self):
        case = self.case
        self.assertEqual(planning_batch_gaps(case["inventory"], case["batches"], case["reconciled"], case["cross_cutting_refs"], case["batch_budget"]), [])
        self.assertEqual(len(case["batches"]), 2)

    def test_missing_batch_entry_and_missing_reconciliation_are_distinct(self):
        case = self.case
        case["batches"][1]["processed"].remove("REQ-HIST")
        case["reconciled"].remove("REQ-HIST")
        gaps = planning_batch_gaps(case["inventory"], case["batches"], case["reconciled"], case["cross_cutting_refs"], case["batch_budget"])
        self.assertIn("not_processed:REQ-HIST", gaps)
        self.assertIn("not_reconciled:REQ-HIST", gaps)

    def test_missing_cross_cutting_clause_and_budget_overflow_are_not_silent(self):
        case = self.case
        case["batches"][0]["context_refs"].remove("REQ-DATE")
        gaps = planning_batch_gaps(case["inventory"], case["batches"], case["reconciled"], case["cross_cutting_refs"], case["batch_budget"])
        self.assertIn("missing_cross_cutting:B-1:REQ-DATE", gaps)
        case["batches"][0]["context_refs"].extend(["REQ-DATE", "REQ-HIST"])
        gaps = planning_batch_gaps(case["inventory"], case["batches"], case["reconciled"], case["cross_cutting_refs"], case["batch_budget"])
        self.assertIn("budget_exceeded:B-1", gaps)

    def test_identified_id_coverage_does_not_prove_all_source_regions_interpreted(self):
        case = self.case
        self.assertEqual(planning_batch_gaps(case["inventory"], case["batches"], case["reconciled"], case["cross_cutting_refs"], case["batch_budget"]), [])
        unprocessed = [ref for ref, status in case["source_regions"].items() if status != "processed"]
        self.assertEqual(unprocessed, ["ANNEX:p1"])


class EffortBoundaryControls(unittest.TestCase):
    def setUp(self):
        self.cases = {case["id"]: case for case in copy.deepcopy(FIXTURES["effort_boundary_cases"])}

    def test_rfp_shapes_surface_declared_bounds_and_review_findings(self):
        for case in self.cases.values():
            with self.subTest(case=case["id"]):
                self.assertEqual(boundary_findings(case), case["expected_findings"])

    def test_unbounded_dimension_prevents_complete_estimate_but_can_remain_partial(self):
        case = self.cases["EB-02"]
        self.assertIn("unsupported_complete_estimate", boundary_findings(case))
        case["estimate"]["complete"] = False
        self.assertEqual(boundary_findings(case), ["unbounded_dimension:interface_complexity"])

    def test_one_assumption_can_bound_multiple_dimensions_without_duplicate_authority(self):
        case = self.cases["EB-01"]
        refs = [dimension["assumption_refs"][0] for dimension in case["dimensions"]]
        self.assertEqual(refs.count("ASM-API"), 2)
        self.assertEqual(sum(a["id"] == "ASM-API" for a in case["assumptions"]), 1)
        self.assertEqual(boundary_findings(case), [])
        self.assertEqual(case["assumptions"][0]["client_position"], "unknown")
        self.assertEqual(case["estimate"]["basis"], "judgment")
        self.assertEqual(case["estimate"]["supplied_benchmarks"], [])

    def test_hidden_or_dangling_boundary_and_defect_exclusion_are_visible(self):
        case = self.cases["EB-01"]
        case["exposed_in_response"].remove("ASM-REV")
        case["dimensions"][0]["assumption_refs"] = ["ASM-ABSENT"]
        case["defect_correction_included"] = False
        findings = boundary_findings(case)
        self.assertIn("boundary_not_exposed:ASM-REV", findings)
        self.assertIn("unknown_assumption:interface_count:ASM-ABSENT", findings)
        self.assertIn("defect_correction_review_required", findings)
        self.assertIn("unsupported_complete_estimate", findings)

    def test_client_rejection_and_answer_contradiction_remain_distinct(self):
        rejected = self.cases["EB-03"]
        contradiction = self.cases["EB-04"]
        self.assertEqual(boundary_findings(rejected), ["client_terms_conflict:ASM-REV"])
        self.assertEqual(boundary_findings(contradiction), ["answer_conflict:ASM-COUNT"])
        self.assertEqual(contradiction["assumptions"][0]["client_position"], "unknown")


class FeedbackContextControls(unittest.TestCase):
    def setUp(self):
        self.case = copy.deepcopy(FIXTURES["feedback_context_case"])

    def test_existing_task_contract_receives_feedback_and_targeted_context(self):
        case = self.case
        initial_contract = copy.deepcopy(case["task"])
        context = feedback_context(case)
        self.assertEqual(context["status"], "prepared")
        self.assertEqual(context["task"], initial_contract)
        self.assertEqual(context["feedback"]["id"], "FB-12")
        self.assertEqual(context["feedback"]["question_ref"], "Q-12@1")
        self.assertEqual(context["feedback"]["original_candidate_ref"], "ANS-12@1")
        self.assertEqual(context["feedback"]["evidence_refs"], ["SRC-RECON@1"])
        self.assertEqual(context["current_wp_refs"], ["WP-INT@1"])
        self.assertEqual(context["mandatory_constraints"], ["SRC-LOCALITY@1"])
        self.assertNotIn("conversation", context)

    def test_feedback_does_not_apply_change_and_reviewed_patch_preserves_other_wp(self):
        case = self.case
        status, unchanged = apply_plan_proposal(case["current_plan"], case["proposal"], approved=False)
        self.assertEqual(status, "review_required")
        self.assertEqual(unchanged, case["current_plan"])
        status, revised = apply_plan_proposal(case["current_plan"], case["proposal"], approved=True)
        self.assertEqual(status, "proposed_revision_applied")
        self.assertEqual(revised["wp_revisions"]["WP-INT"], 2)
        self.assertEqual(revised["wp_revisions"]["WP-AUTH"], 3)
        self.assertEqual(revised["coverage"], case["current_plan"]["coverage"])

    def test_historical_feedback_does_not_silently_change_newer_base(self):
        case = self.case
        case["current_plan"]["wp_revisions"]["WP-INT"] = 2
        context = feedback_context(case)
        self.assertEqual(context["feedback"]["target_wp_ref"], "WP-INT@1")
        self.assertEqual(context["current_wp_refs"], ["WP-INT@2"])
        status, unchanged = apply_plan_proposal(case["current_plan"], case["proposal"], approved=True)
        self.assertEqual(status, "rebind_required")
        self.assertEqual(unchanged, case["current_plan"])

    def test_unknown_impact_or_mandatory_budget_overflow_requires_escalation(self):
        for field in ("impact_known", "budget_allows_mandatory"):
            with self.subTest(field=field):
                case = copy.deepcopy(self.case)
                case[field] = False
                self.assertEqual(feedback_context(case), {"status": "expand_or_escalate"})

    def test_original_question_feedback_reopens_initial_interpretation_and_wp(self):
        case = copy.deepcopy(FIXTURES["question_discovery_feedback_case"])
        rfp, initial, feedback = case["rfp"], case["initial_interpretation"], case["feedback"]
        self.assertTrue(initial["question_registered"])
        self.assertFalse(initial["third_interface_recorded"])
        self.assertEqual(feedback["origin_task"], "AI-08")
        self.assertEqual(feedback["question_ref"], rfp["question_ref"])
        self.assertEqual(feedback["evidence_refs"], [rfp["question_source_ref"]])
        self.assertEqual(feedback["status"], "pending_review")
        finding = case["reviewed_source_finding"]  # Supplied reviewer judgment, not semantic detection.
        self.assertEqual(finding["source_ref"], rfp["source_ref"])
        self.assertFalse(finding["new_client_clarification"])
        self.assertEqual(finding["decision"], "confirmed_omitted_requirement")
        contexts = case["reentry_contexts"]
        self.assertEqual([c["task"] for c in contexts], ["AI-01", "AI-04", "AI-05"])
        for context in contexts:
            self.assertEqual(context["feedback_ref"], feedback["id"])
            self.assertEqual(context["evidence_refs"], feedback["evidence_refs"])
        self.assertEqual(contexts[1]["reviewed_requirement_ref"], finding["requirement_ref"])
        self.assertEqual(contexts[2]["reviewed_requirement_ref"], finding["requirement_ref"])
        planning = case["planning_context"]
        planning["feedback"] = feedback
        prepared = feedback_context(planning)
        self.assertEqual(prepared["task"], planning["task"])
        self.assertEqual(prepared["current_wp_refs"], [initial["wp_ref"]])
        self.assertEqual(prepared["feedback"]["evidence_refs"], [rfp["question_source_ref"]])
        status, pending = apply_plan_proposal(planning["current_plan"], case["proposal"], approved=False)
        self.assertEqual(status, "review_required")
        self.assertEqual(pending, planning["current_plan"])
        status, approved = apply_plan_proposal(planning["current_plan"], case["proposal"], approved=True)
        self.assertEqual(status, "proposed_revision_applied")
        self.assertEqual(approved["wp_revisions"], {"WP-INT": 2, "WP-AUTH": 3})

    def test_diagnosis_can_start_without_an_accepted_correction(self):
        case = copy.deepcopy(FIXTURES["learning_diagnosis_case"])
        context = learning_diagnosis_context(case)
        self.assertEqual(context["status"], "ready_to_diagnose")
        self.assertIsNone(context["accepted_correction_ref"])
        self.assertFalse(context["activation_authorised"])
        case["accepted_correction_ref"] = "CORRECTION@1"
        self.assertEqual(learning_diagnosis_context(case)["accepted_correction_ref"], "CORRECTION@1")
        case["manifest_ref"] = None
        self.assertEqual(learning_diagnosis_context(case), {"status": "blocked", "missing": ["manifest_ref"]})

    def test_review_feedback_does_not_dispatch_or_auto_approve_a_reviewer(self):
        case = copy.deepcopy(FIXTURES["reviewer_feedback_case"])
        self.assertEqual(reviewer_feedback_context(case), {"status": "not_invoked"})
        case["requested"] = True
        context = reviewer_feedback_context(case)
        self.assertEqual(context["status"], "context_prepared")
        self.assertEqual(context["task"], "AI-09")
        self.assertEqual(context["prior_verdict_ref"], "RV-OLD@1")
        self.assertEqual(context["original_evidence_refs"], ["SRC-SLA@1"])
        self.assertFalse(context["feedback_is_approval"])


class TwoTierScenarioControls(unittest.TestCase):
    def setUp(self):
        self.cases = {case["id"]: copy.deepcopy(case) for case in FLOW_CASES}

    def test_independent_expectations_cover_all_existing_rfp_shapes(self):
        self.assertEqual(set(self.cases), set(CASES))
        for case in self.cases.values():
            with self.subTest(case=case["id"]):
                self.assertEqual(reference_readiness(case), case["expected"])

    def test_unprocessed_inventory_or_missing_approval_blocks_tier1(self):
        case = self.cases["defined_implementation"]
        case["units"][0]["state"] = "pending"
        for field in ("plan_approved", "assessment_allows"):
            variant = copy.deepcopy(case)
            variant[field] = False
            self.assertEqual(reference_readiness(variant)["next_actions"], ["complete_initial_plan"])
        case["processed_requirements"].remove("REQ-DEL")
        self.assertFalse(reference_readiness(case)["tier1_start"])
        self.assertNotIn("answer:Q-INT", reference_readiness(case)["next_actions"])

    def test_same_section_can_plan_before_tier2_answer_is_ready(self):
        case = self.cases["defined_implementation"]
        self.assertEqual(reference_readiness(case)["next_actions"], ["plan_delivery"])
        case["schedule"] = "current"
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-DEL", "calculate_price"])
        case["rate"] = "missing"
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-DEL"])

    def test_tier1_unreviewed_or_new_finding_blocks_normal_planning(self):
        case = self.cases["defined_implementation"]
        case["units"][0]["state"] = "pending"
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-INT"])
        case["units"][0]["state"] = "reviewed"
        case["blocking_finding"] = True
        self.assertEqual(reference_readiness(case)["next_actions"], ["resolve_planning_basis"])

    def test_discovery_unknown_does_not_create_firm_schedule(self):
        case = self.cases["discovery_led"]
        self.assertEqual(reference_readiness(case)["next_actions"], ["plan_conditional_delivery"])
        case["schedule_inputs"] = "missing"
        self.assertEqual(reference_readiness(case)["next_actions"], [])

    def test_price_question_waits_for_current_price_and_rate(self):
        case = self.cases["team_capacity"]
        case["rate"] = "missing"
        self.assertEqual(reference_readiness(case)["next_actions"], [])
        case["rate"] = "ready"
        self.assertEqual(reference_readiness(case)["next_actions"], ["calculate_price"])
        case["price"] = "current"
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-PRICE"])
        self.assertEqual(capacity_amount(CASES["team_capacity"]["wps"][0]["capacity"])[0], Decimal("240"))

    def test_manual_question_neither_dispatches_ai08_nor_invents_a_wp(self):
        case = self.cases["factual_no_work"]
        self.assertEqual(reference_readiness(case)["next_actions"], ["manual_handoff:Q-CERT"])
        self.assertFalse(reference_readiness(case)["tier1_start"])
        self.assertEqual(CASES["factual_no_work"]["wps"], [])
        self.assertTrue(case["units"][0]["source_ref"] and case["units"][0]["output_position"])

    def test_estimate_fixtures_expose_roles_and_dimensions_without_fabricated_facts(self):
        for case in CASES.values():
            for wp in case["wps"]:
                if wp.get("estimate_days") is None:
                    continue
                with self.subTest(case=case["id"], wp=wp["id"]):
                    basis = wp["estimate_basis"]
                    self.assertEqual(sum(Decimal(row["days"]) for row in basis["role_effort_days"]), Decimal(wp["estimate_days"]))
                    for dimension in basis["dimensions"]:
                        self.assertIn(dimension["assumption_ref"], wp["assumptions"])
                        self.assertTrue(dimension["proposed_bound"])
                        self.assertEqual(dimension["authority"], "synthetic_proposed")
        unknown = next(w for w in CASES["discovery_led"]["wps"] if w["id"] == "WP-IMPL")
        self.assertIsNone(unknown["estimate_basis"]["role_effort_days"])
        self.assertIsNone(unknown["estimate_basis"]["dimensions"][0]["proposed_bound"])


class IntakeAndAnswerReviewControls(unittest.TestCase):
    def test_every_answer_needs_exact_ai09_review_then_human_approval(self):
        clean = {"candidate_ref": "ANSWER@1", "severity": "none", "scope": "answer_only", "issue_id": None}
        self.assertEqual(reference_answer_gate("ANSWER@1", False, None, None), "structural_repair")
        self.assertEqual(reference_answer_gate("ANSWER@1", True, None, "approved"), "ai09_review_required")
        self.assertEqual(reference_answer_gate("ANSWER@2", True, clean, "approved"), "stale_review")
        self.assertEqual(reference_answer_gate("ANSWER@1", True, clean, None), "human_review_required")
        self.assertEqual(reference_answer_gate("ANSWER@1", True, clean, "approved"), "accepted")

    def test_intake_correction_receives_prior_output_and_full_batch_recheck(self):
        prior = {"source_ref": "RFP-INT:p1", "candidate_ref": "EXTRACT@1", "output": "Two interfaces"}
        finding = {"candidate_ref": "EXTRACT@1", "severity": "serious", "source_ref": "RFP-INT:p1", "issue_id": "missing-third"}
        self.assertEqual(reference_intake_review("EXTRACT@1", finding), "revise_intake_then_review_full_batch")
        revision_context = {"prior_output": prior, "feedback": finding, "source_ref": prior["source_ref"], "current_context": "PROFILE@1"}
        self.assertEqual(revision_context["prior_output"]["candidate_ref"], finding["candidate_ref"])
        self.assertEqual(revision_context["feedback"]["source_ref"], revision_context["source_ref"])
        self.assertEqual(reference_intake_review("EXTRACT@2", finding), "stale_review")
        next_review = {"candidate_ref": "EXTRACT@2", "severity": "minor", "source_ref": "RFP-INT:p1", "issue_id": "wording"}
        self.assertEqual(reference_intake_review("EXTRACT@2", next_review), "human_review")
        self.assertEqual(reference_intake_review("EXTRACT@2", {**next_review, "severity": "uncertain"}), "human_escalation")

    def test_serious_answer_omission_revises_then_repeated_issue_escalates(self):
        first = {"candidate_ref": "ANSWER@1", "severity": "serious", "scope": "answer_only", "issue_id": "missing-validation"}
        self.assertEqual(reference_answer_review("ANSWER@1", first), "revise_answer_then_review")
        second = {**first, "candidate_ref": "ANSWER@2"}
        self.assertEqual(reference_answer_review("ANSWER@2", second, first), "human_escalation")
        self.assertEqual(reference_answer_review("ANSWER@2", first), "stale_review")
        corrected = {**second, "severity": "minor", "issue_id": "wording"}
        self.assertEqual(reference_answer_review("ANSWER@2", corrected, first), "human_review")
        self.assertEqual(reference_answer_review("ANSWER@2", {**second, "recurrence": "uncertain"}, first), "human_escalation")

    def test_wp_discovery_requires_rethink_and_separate_approval(self):
        case = FIXTURES["question_discovery_feedback_case"]
        finding = {"candidate_ref": "ANSWER@1", "severity": "serious", "scope": "wp_rethink", "issue_id": "third-interface"}
        self.assertEqual(reference_answer_review("ANSWER@1", finding), "human_rethink_decision")
        answer = {"content": "The third interface may be missing from the current plan.", "findings": [finding], "wp_refs": ["WP-INT@1"]}
        self.assertEqual(answer_authority_violations(answer), [])
        answer["wp_candidates"] = [{"id": "WP-INT", "revision": 2}]
        answer["new_effort_days"] = "8"
        self.assertEqual(answer_authority_violations(answer), ["new_effort_days", "wp_candidates"])
        base, proposal = case["planning_context"]["current_plan"], case["proposal"]
        self.assertEqual(reference_rethink("pending", "approved"), {"dispatch": None, "effective_change": False})
        self.assertEqual(reference_rethink("rejected", "approved"), {"dispatch": None, "effective_change": False})
        self.assertEqual(reference_rethink("authorised", "pending"), {"dispatch": "AI-05", "effective_change": False})
        status, pending = apply_plan_proposal(base, proposal, approved=False)
        self.assertEqual(status, "review_required")
        self.assertEqual(pending, base)
        # Rethink authorisation permits AI-05 to propose, but is not approval of that proposal.
        self.assertEqual(reference_rethink("authorised", "approved"), {"dispatch": "AI-05", "effective_change": True})
        self.assertEqual(apply_plan_proposal(base, proposal, approved=True)[1]["wp_revisions"]["WP-INT"], 2)

    def test_changed_wp_reopens_affected_answers_and_scenario_only(self):
        case = FIXTURES["change_case"]
        revised, impacted = apply_proposal(case["base_wp"], case["proposal"], "approved", case["dependencies"])
        self.assertEqual(impacted, case["expected_affected"])
        self.assertTrue(set(case["unrelated"]).isdisjoint(impacted))
        self.assertEqual(revised["days"], "38")

    def test_original_rfp_discovery_replans_before_timeline_answer(self):
        case = copy.deepcopy(next(c for c in FLOW_CASES if c["id"] == "known_requirement_initial_omission"))
        case["units"].append({"id": "Q-DEL", "tier": "tier2", "state": "pending", "requires": ["schedule"], "source_ref": "RFP:p3", "output_position": "3"})
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-THIRD"])
        issue = {"candidate_ref": "ANS-THIRD@1", "severity": "serious", "scope": "wp_rethink", "issue_id": "third-interface"}
        self.assertEqual(reference_answer_review("ANS-THIRD@1", issue), "human_rethink_decision")
        case["blocking_finding"] = True
        self.assertEqual(reference_readiness(case)["next_actions"], ["resolve_planning_basis"])
        self.assertFalse(reference_rethink("authorised", "pending")["effective_change"])
        self.assertTrue(reference_rethink("authorised", "approved")["effective_change"])
        case["blocking_finding"] = False
        case["units"][0]["state"] = "pending"  # Prior answer consumed the revised WP.
        self.assertEqual(reference_readiness(case)["next_actions"], ["answer:Q-INT", "answer:Q-THIRD"])
        for unit in case["units"]:
            if unit["tier"] == "tier1":
                unit["state"] = "reviewed"
        self.assertEqual(reference_readiness(case)["next_actions"], ["plan_delivery"])
        case["schedule"] = "current"
        self.assertIn("answer:Q-DEL", reference_readiness(case)["next_actions"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
