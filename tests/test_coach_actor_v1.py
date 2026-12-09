import ast
import io
import json
import math
import unittest
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter


NOTEBOOK = Path(__file__).resolve().parents[1] / "GGA_notebook.ipynb"
HELPER_NAMES = {
    "ACTOR_EVENT_GUIDANCE",
    "ACTOR_REVIEW_EVENTS",
    "Agent",
    "actor_strategy",
    "CoachPlan",
    "COACH_RULES",
    "COACH_TIMEOUT_SECONDS",
    "IMMEDIATE_REVIEW_EVENTS",
    "MAX_RECENT_ACTIONS",
    "generation_prompt",
    "parse_actor_reply",
    "parse_coach_reply",
    "reconstruct_actor_reply",
    "RULES",
    "review_trigger",
    "START",
    "to_pixels",
    "valid_action_shape",
    "valid_number",
}


class FakeAction:
    def __init__(self, tool, params=None):
        self.tool = tool
        self.params = params


class FakeProcessor:
    def apply_chat_template(self, messages, add_generation_prompt):
        return "rendered" if add_generation_prompt else "plain"

    def __call__(self, **kwargs):
        return FakeInputs(input_ids=FakeTokenIds())

    def decode(self, tokens, skip_special_tokens):
        return tokens.text


class FakeTokenIds:
    shape = (1, 0)


class FakeInputs(dict):
    def to(self, device):
        return self


class FakeOutput:
    def __init__(self, text):
        self.text = text

    def __getitem__(self, _key):
        return self


class FakeModel:
    device = "cpu"

    def __init__(self, replies):
        self.replies = iter(replies)

    def generate(self, **_kwargs):
        return FakeOutput(next(self.replies))


class FakeImage:
    @classmethod
    def open(cls, _buffer):
        return cls()

    def convert(self, _mode):
        return self

    def thumbnail(self, _size):
        pass


def load_helpers():
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    source = "".join(notebook["cells"][3]["source"])
    tree = ast.parse(source)
    nodes = []
    found = set()
    for node in tree.body:
        name = getattr(node, "name", None)
        if name in HELPER_NAMES:
            nodes.append(node)
            found.add(name)
        elif isinstance(node, ast.Assign):
            names = {target.id for target in node.targets if isinstance(target, ast.Name)}
            if names & HELPER_NAMES:
                nodes.append(node)
                found.update(names & HELPER_NAMES)
    if found != HELPER_NAMES:
        raise AssertionError(f"Missing Coach helpers: {sorted(HELPER_NAMES - found)}")
    namespace = {
        "Action": FakeAction,
        "dataclass": dataclass,
        "deque": deque,
        "json": json,
        "math": math,
        "perf_counter": perf_counter,
        "processor": FakeProcessor(),
        "Image": object,
    }
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(NOTEBOOK), "exec"), namespace)
    return namespace


class CoachActorHelpersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helpers = load_helpers()

    def test_coach_revision_requires_and_parses_complete_plan(self):
        decision, plan, revised = self.helpers["parse_coach_reply"](
            '{"decision":"revise","plan":{"goal":"survive","priorities":["dodge"],'
            '"avoid":["standing still"],"reassess_when":["health drops"]}}',
            None,
        )
        self.assertEqual(decision, "revise")
        self.assertTrue(revised)
        self.assertEqual(plan.goal, "survive")
        self.assertEqual(plan.priorities, ("dodge",))

    def test_keep_preserves_existing_plan_without_counting_revision(self):
        current = self.helpers["CoachPlan"]("survive", ("dodge",), (), ("health drops",))
        decision, plan, revised = self.helpers["parse_coach_reply"](
            '{"decision":"keep"}', current
        )
        self.assertEqual(decision, "keep")
        self.assertIs(plan, current)
        self.assertFalse(revised)

    def test_invalid_coach_reply_does_not_create_a_plan(self):
        with self.assertRaises(ValueError):
            self.helpers["parse_coach_reply"]('{"decision":"keep"}', None)
        with self.assertRaises(ValueError):
            self.helpers["parse_coach_reply"]('{"decision":"revise","plan":{}}', None)

    def test_malformed_review_metadata_does_not_discard_a_valid_action(self):
        action, effect, event, malformed = self.helpers["parse_actor_reply"](
            '{"action":{"tool":"click","params":{"x":500,"y":500}},'
            '"expected_effect":"open menu","review_event":[]}',
            1000,
            1000,
        )
        self.assertEqual(action.tool, "click")
        self.assertEqual(action.params, {"x": 500, "y": 500})
        self.assertEqual(effect, "open menu")
        self.assertEqual(event, "none")
        self.assertFalse(malformed)

    def test_malformed_actor_action_keeps_skip_fallback(self):
        action, effect, event, malformed = self.helpers["parse_actor_reply"]("not json", 1000, 1000)
        self.assertEqual(action.tool, "skip")
        self.assertEqual(effect, "malformed_actor_action")
        self.assertEqual(event, "none")
        self.assertTrue(malformed)

    def test_malformed_action_shapes_and_nonfinite_coordinates_return_skip(self):
        parse = self.helpers["parse_actor_reply"]
        for action in (
            {"tool": "click", "params": {}},
            {"tool": "press_key", "params": {"key": ""}},
            {"tool": "unknown", "params": {}},
            {"tool": "move", "params": {"x": 1e309, "y": 2}},
            {"tool": "sequence", "params": {"steps": ["bad"]}},
        ):
            reply = json.dumps({"action": action, "expected_effect": "x", "review_event": "none"})
            parsed, _effect, _event, malformed = parse(reply, 1000, 1000)
            self.assertEqual(parsed.tool, "skip")
            self.assertTrue(malformed)

    def test_valid_sequence_action_is_accepted(self):
        reply = '{"action":{"tool":"sequence","params":{"steps":[{"keys":["w"],'
        reply += '"buttons":[],"duration_ms":0}]}},"expected_effect":"move","review_event":"none"}'
        action, _effect, _event, malformed = self.helpers["parse_actor_reply"](reply, 1000, 1000)
        self.assertEqual(action.tool, "sequence")
        self.assertFalse(malformed)

    def test_actor_generation_prompt_includes_json_prefix(self):
        prompt = self.helpers["generation_prompt"]([], '{"action":')
        self.assertEqual(prompt, 'rendered{"action":')

    def test_actor_completion_restores_prefill_before_action_parsing(self):
        raw_reply = self.helpers["reconstruct_actor_reply"](
            '{"tool":"click","params":{"x":500,"y":500}},'
            '"expected_effect":"open menu","review_event":"none"}'
        )
        action, effect, event, malformed = self.helpers["parse_actor_reply"](raw_reply, 1000, 1000)
        self.assertEqual(action.tool, "click")
        self.assertEqual(effect, "open menu")
        self.assertEqual(event, "none")
        self.assertFalse(malformed)

    def test_agent_step_parses_the_prefilled_actor_completion(self):
        self.helpers["processor"] = FakeProcessor()
        self.helpers["model"] = FakeModel(
            [
                '{"decision":"revise","plan":{"goal":"survive","priorities":["dodge"],'
                '"avoid":[],"reassess_when":["health drops"]}}',
                '{"tool":"click","params":{"x":500,"y":500}},'
                '"expected_effect":"open menu","review_event":"none"}',
            ]
        )
        self.helpers["Image"] = FakeImage
        self.helpers["io"] = io
        agent = self.helpers["Agent"]()
        observation = type(
            "Observation",
            (),
            {
                "elapsed_s": 0,
                "history": [],
                "frames": [],
                "image": b"frame",
                "info": {
                    "description": "test game",
                    "controls": "mouse",
                    "width": 1000,
                    "height": 1000,
                },
            },
        )()

        action = agent.step(observation, None)

        self.assertEqual(action.tool, "click")
        self.assertTrue(agent.last_action.startswith('{"action":{"tool":"click"'))
        self.assertEqual(agent.valid_actor_actions, 1)
        self.assertEqual(agent.malformed_actor_replies, 0)

    def test_coach_plan_replaces_the_baseline_only_strategy(self):
        strategy = self.helpers["actor_strategy"]
        self.assertIn("keep firing", strategy(None))
        plan = self.helpers["CoachPlan"]("protect the core", ("build defenses",), (), ("core is hit",))
        guided = strategy(plan)
        self.assertIn("protect the core", guided)
        self.assertIn("build defenses", guided)
        self.assertNotIn("keep firing", guided)

    def test_actor_reports_progress_per_decision_and_infers_visual_failures(self):
        rules = self.helpers["RULES"] + "\n" + self.helpers["ACTOR_EVENT_GUIDANCE"]
        self.assertIn("Report no_progress for each decision", rules)
        self.assertIn("do not wait to observe several actions", rules)
        self.assertIn("expected effect", rules)
        self.assertIn("repeated_action_failure", rules)

    def test_coach_timeout_keeps_last_valid_plan(self):
        agent = self.helpers["Agent"]()
        plan = self.helpers["CoachPlan"]("survive", ("dodge",), (), ("health drops",))
        agent.plan = plan
        agent._generate = lambda *args, **kwargs: (_ for _ in ()).throw(TimeoutError("late"))
        observation = type("Observation", (), {"info": {"description": "game", "controls": "arrows"}})()
        agent._review_plan("health_or_resource_loss", observation, [])
        self.assertIs(agent.plan, plan)
        self.assertEqual(agent.last_coach_event["status"], "timeout")
        self.assertEqual(agent.coach_timeouts, 1)

    def test_initial_accepted_plan_is_in_the_coach_trace_event(self):
        agent = self.helpers["Agent"]()
        agent._generate = lambda *args, **kwargs: (
            '{"decision":"revise","plan":{"goal":"survive","priorities":["dodge"],'
            '"avoid":[],"reassess_when":["health drops"]}}'
        )
        observation = type("Observation", (), {"info": {"description": "game", "controls": "arrows"}})()
        agent._review_plan("game_start", observation, [])
        self.assertEqual(agent.last_coach_event["status"], "accepted")
        self.assertEqual(agent.last_coach_event["plan"]["goal"], "survive")

    def test_actor_reply_counts_distinguish_valid_actions_from_malformed_skips(self):
        agent = self.helpers["Agent"]()
        agent.record_actor_reply(FakeAction("click"), False)
        agent.record_actor_reply(FakeAction("skip"), False)
        agent.record_actor_reply(FakeAction("skip"), True)
        self.assertEqual(agent.valid_actor_actions, 1)
        self.assertEqual(agent.malformed_actor_replies, 1)

    def test_game_reset_clears_plan_and_recent_state(self):
        agent = self.helpers["Agent"]()
        agent.plan = self.helpers["CoachPlan"]("survive", ("dodge",), (), ("health drops",))
        agent.no_progress_decisions = 5
        agent.failed_action_streak = 2
        agent.pending_review_event = "repeated_action_failure"
        agent.initial_coach_attempted = True
        agent.recent_actions.append({"turn": 1})
        agent._reset_game()
        self.assertIsNone(agent.plan)
        self.assertEqual(agent.no_progress_decisions, 0)
        self.assertEqual(agent.failed_action_streak, 0)
        self.assertIsNone(agent.pending_review_event)
        self.assertFalse(agent.initial_coach_attempted)
        self.assertEqual(len(agent.recent_actions), 0)

    def test_repeated_failed_tool_results_schedule_coach_review(self):
        agent = self.helpers["Agent"]()
        agent.plan = self.helpers["CoachPlan"]("survive", ("dodge",), (), ("health drops",))
        agent.recent_actions.append({"turn": 2, "action_result": None})
        agent.record_action_result({"ok": False, "error": "refused"})
        self.assertEqual(agent.failed_action_streak, 1)
        self.assertIsNone(agent.pending_review_event)
        agent.record_action_result({"ok": False, "error": "refused"})
        self.assertEqual(agent.pending_review_event, "repeated_action_failure")
        self.assertEqual(agent.pending_review_event_source, "tool_result")
        self.assertEqual(agent.recent_actions[-1]["action_result"]["error"], "refused")

    def test_main_notebook_keeps_baseline_setup_and_server_interface(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        setup = "".join(notebook["cells"][1]["source"])
        server = "".join(notebook["cells"][9]["source"])
        self.assertIn("gemma-4-31b-it-qat-w4a16-ct", setup)
        self.assertIn("GGA_SEED='0'", setup)
        self.assertIn("GGAInferenceServer().run()", server)
        tree = ast.parse("".join(notebook["cells"][3]["source"]))
        agent = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Agent")
        step = next(node for node in agent.body if isinstance(node, ast.FunctionDef) and node.name == "step")
        self.assertEqual([arg.arg for arg in step.args.args], ["self", "obs", "tools"])

    def test_notebook_agent_section_describes_coach_json_schema(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        agent_markdown = "".join(notebook["cells"][2]["source"])
        self.assertIn("Coach", agent_markdown)
        self.assertIn('{"action":', agent_markdown)
        self.assertNotIn('first characters, `{"tool":"`', agent_markdown)
        self.assertNotIn("REPLY_SECONDS", agent_markdown)

    def test_latency_percentiles_use_interpolation(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        source = "".join(notebook["cells"][5]["source"])
        tree = ast.parse(source)
        percentile = next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == "percentile"
        )
        namespace = {}
        exec(compile(ast.Module(body=[percentile], type_ignores=[]), str(NOTEBOOK), "exec"), namespace)
        self.assertEqual(namespace["percentile"]([0, 10], 0.5), 5.0)
        self.assertEqual(namespace["percentile"]([0, 10], 0.95), 9.5)

    def test_play_trace_helpers_and_fields_are_not_duplicated(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        tree = ast.parse("".join(notebook["cells"][5]["source"]))
        helpers = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == "log_agent_events"
        ]
        self.assertEqual(len(helpers), 1)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
                continue
            if node.func.id == "log_event":
                names = [keyword.arg for keyword in node.keywords if keyword.arg is not None]
                self.assertEqual(len(names), len(set(names)), f"duplicate log fields at line {node.lineno}")

    def test_review_trigger_waits_five_decisions_for_no_progress(self):
        trigger = self.helpers["review_trigger"]
        self.assertEqual(trigger(False, None, 0, 0), "game_start")
        self.assertIsNone(trigger(True, "no_progress", 4, 0))
        self.assertEqual(trigger(True, "no_progress", 5, 0), "no_progress_5_decisions")
        self.assertEqual(
            trigger(True, "health_or_resource_loss", 0, 0), "health_or_resource_loss"
        )
        self.assertEqual(trigger(True, None, 0, 2), "repeated_action_failure")


if __name__ == "__main__":
    unittest.main()
