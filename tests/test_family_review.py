"""The semantic audit must preserve its weighted, outcome-hidden sampling protocol."""

import numpy as np
import pandas as pd

from src.data.eda import REFERENCE, EXTENSION, RANDOM
from src.models.family_review import QUOTAS, select_families


def candidates():
    return pd.DataFrame([dict(cluster=group*1000+i, cartoon=group*100+i,
        cohort=cohort, size=2+i%9) for group,cohort in enumerate(QUOTAS)
        for i in range(100)])


def test_sampling_respects_quotas_and_has_no_repeated_families():
    sample = select_families(candidates())
    assert sample.groupby('cohort').size().to_dict() == QUOTAS
    assert sample.cluster.is_unique and len(sample) == 24


def test_sampling_is_reproducible_and_independent_of_outcomes_and_row_order():
    frame = candidates()
    expected = select_families(frame)
    frame['rating'] = np.random.default_rng(3).normal(size=len(frame))
    actual = select_families(frame.sample(frac=1, random_state=7))
    pd.testing.assert_frame_equal(expected, actual.drop(columns='rating'))


def test_size_weights_favour_large_families_over_repeated_draws():
    frame = pd.DataFrame(dict(cluster=range(40), cartoon=range(40), cohort=RANDOM,
                              size=[200]+[2]*39))
    selected = [select_families(frame, seed=i).cluster.eq(0).any() for i in range(30)]
    assert sum(selected) >= 25  # A uniform two-family sample would include it only ~5% of the time.


def test_preparing_again_preserves_recorded_human_decisions(tmp_path, monkeypatch):
    from src.models import family_review
    path = tmp_path / 'review.csv'
    pd.DataFrame(dict(case_id=[1], human_label=['uncertain'], reviewer=['Reviewer A'])).to_csv(path,index=False)
    monkeypatch.setattr(family_review, 'REVIEW', path)
    before = path.read_bytes()
    result = family_review.prepare(tmp_path/'missing_bundle', tmp_path/'missing_cache')
    assert result.human_label.tolist() == ['uncertain']
    assert path.read_bytes() == before


def test_summary_uses_author_corrections_without_rewriting_initial_proposals(tmp_path, monkeypatch):
    from src.models import family_review
    path = tmp_path / 'review.csv'
    pd.DataFrame(dict(case_id=[1, 2], cohort=[REFERENCE]*2, size=[2, 3],
        proposed_label=['same_punchline']*2,
        human_label=['shared_topic_only', ''])).to_csv(path, index=False)
    monkeypatch.setattr(family_review, 'REVIEW', path)
    result = family_review.summary().loc[REFERENCE]
    assert result.Same_punchline == result.Contrastive == result.Human_confirmed == 1
    assert pd.read_csv(path).proposed_label.eq('same_punchline').all()
