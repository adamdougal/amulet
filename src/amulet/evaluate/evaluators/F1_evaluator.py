from amulet.evaluate.evaluators.evaluator import Evaluator, EvaluatorResult
from amulet.evaluate.evaluators.precision_evaluator import PrecisionEvaluator
from amulet.evaluate.evaluators.recall_evaluator import RecallEvaluator


class F1Evaluator(Evaluator):
    def __call__(
        self, *, search_result: list, ground_truth: list, **kwargs
    ) -> EvaluatorResult:
        if not isinstance(search_result, list) or not isinstance(ground_truth, list):
            return EvaluatorResult(0)

        precision = PrecisionEvaluator(target_field=self.target_field)(
            search_result=search_result,
            ground_truth=ground_truth,
        ).score
        recall = RecallEvaluator(target_field=self.target_field)(
            search_result=search_result,
            ground_truth=ground_truth,
        ).score

        div = precision + recall

        if div == 0:
            return EvaluatorResult(0)

        score = round(2 * precision * recall / div, 2)

        return EvaluatorResult(score)
