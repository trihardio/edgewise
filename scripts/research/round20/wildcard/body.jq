.data.title, (.data.publishDate|tostring), (.data.body as $b | (($b|fromjson?) // $b) | if type=="string" then gsub("<[^>]*>+";"|") | gsub("(\\| *)+";"|") else ([.. | .text? // empty]|join("|")) end)
