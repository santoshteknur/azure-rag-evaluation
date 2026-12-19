def acceptable:
  has("reference") and has("citation") and has("answer") and
  .answer==.reference and
  (if .reference==null then .citation==null and .sources==[]
   else (.citation|type=="string" and length>0) and .sources==[.citation] end);
if type != "array" or length == 0 then error("Supply at least one case") else . end
| if (map(.id) | unique | length) != length then error("Duplicate case ID") else . end
| map(if (.id|type) != "string" or (.expected|type) != "boolean" or (.trace|type) != "object"
      then error("Malformed case") else . end
      | {id, expected, actual: (.trace | acceptable)})
| map(select(.expected != .actual))
| if length > 0 then error(tostring) else "All verdicts match" end
