from amulet.evaluate.evaluators.evaluator import Evaluator, EvaluatorResult


class PrecisionEvaluator(Evaluator):
    def __call__(
        self, *, search_result: list, ground_truth: list, **kwargs
    ) -> EvaluatorResult:
        if not isinstance(search_result, list) or not isinstance(ground_truth, list):
            return EvaluatorResult(0)

        if len(search_result) == 0 or len(ground_truth) == 0:
            return EvaluatorResult(0)

        search_result_ids = {
            str(result[self.target_field])
            for result in search_result
            if isinstance(result, dict) and self.target_field in result
        }
        correct_items = search_result_ids.intersection(str(id) for id in ground_truth)

        score = round(len(correct_items) / len(search_result), 2)

        return EvaluatorResult(score)
