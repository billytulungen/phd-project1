********************************************************************************
* _run_crosswalk_native_2008.do
* Thin runner: build the native id_parent_2008 crosswalk.
* The MCP stata_do interface cannot pass arguments, so each anchor year gets a
* one-line runner. All logging happens inside the callee.
* Output: 3. temp/chain_crosswalk_to_2008.csv
********************************************************************************
cd "/Users/billytulungen/PhD Project/2. paper 1"
do "1. dofiles/auxiliary/build_chain_crosswalk_native.do" 2008
