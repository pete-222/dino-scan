# Conversion-only wrapper: stub the unused tensorflow_decision_forests import
# that tensorflowjs 4.22 performs at load time, then run the converter CLI.
import sys, types
sys.modules["tensorflow_decision_forests"] = types.ModuleType("tensorflow_decision_forests")
from tensorflowjs.converters import converter
converter.convert(sys.argv[1:])
