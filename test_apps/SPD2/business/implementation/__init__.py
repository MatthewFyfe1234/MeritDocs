"""What the papers leave open, each choice with its alternatives, picked by the dataset's settings: dataset.json's
   key for each folder or file here names its setting (PARTS). Each choice's default is the method the results so far
   were read with. Nothing here reads the model beyond its objects, save contexts, which reads its forecasts through
   business.project's distribution, so a test's change to it applies, and who used what at a step through
   exposure's executed."""

PARTS = ("fitting", "sampling", "risk")          # dataset.json's keys read here


def settings(T, name):
    """The dataset's settings for one folder or file here, dataset.json's key of that name, {} where it sets none: those
       set on T as the model is loaded (business.load_model). Read here each time, so a test can set others for a
       while (simulation.hooks.implementation); the forecast's memo keeps its samples by this function."""
    return (getattr(T, "implementation", None) or {}).get(name, {})
