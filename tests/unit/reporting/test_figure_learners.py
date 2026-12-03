from ctk_android.enums import Learner
from ctk_android.reporting import figures


def test_report_figures_leave_out_the_post_hoc_score_combination() -> None:
    helper_name = "_trained_learners"

    plotted = getattr(figures, helper_name)()

    assert plotted == tuple(
        learner for learner in Learner if learner is not Learner.RANK_MAX_FEDPROX
    )
