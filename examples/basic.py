git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-tXKoZ5Ke' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-gYkMh6vL' (errno=Operation not permitted)
import galois

from gabidulin import GabidulinCode


code = GabidulinCode(n=6, k=2)
message = galois.GF2.Random((6, 2), seed=1)
codeword = code.encode(message)

error_left = galois.GF2.Random((6, 1), seed=2)
error_right = galois.GF2.Random((1, 6), seed=3)
received = codeword + error_left @ error_right

result = code.decode(received)
print("Decoded:", result.success)
print("Message recovered:", (result.message == message).all())
