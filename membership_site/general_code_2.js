// site names
const main_site_href = "/";

// socket logic

const SOCKET_COMMUNICATION_IP = ""; // wenn nicht statisch dann am besten sowieso dns benutzen 
const SOCKET_DNS = "10.211.154.183"; //"192.168.178.119"; //"torcik.dynv6.net"; // memberpass.dynv6.net
const SOCKET_COMMUNICATION_PORT = 480; // oder '480'?
const connect_attempt_pause_ms = 2000;

var console_output = true;
var decrypted_message = '';
var on_message_receive = function(messageData){};
var on_receive_timeout = function(){};

var socket_connection = null;

var isTimeoutMessage = false;
var timeoutAcitve = false;

const languagePreferenceKeyAllgemein = 'languageMPSite';
const transfersListKey = 'lastTransfersListMPSite';
const acquireSearchHistoryListKey = 'acquireSearchHistoryListMPSite';
const currentSearchHistoryIndexKey = 'currentSearchHistoryIndexMPSite';
const fromSettingsRedirectKey = 'fromSettingsRedirectMPSite'; // page redirection keys 
const fromViewRedirectKey = 'fromViewRedirectMPSite';
const fromMainRedirectKey = 'fromMainRedirectMPSite';
const redirectYes = "redirect";
const redirectNo = "no redirect";
const currentIBANKey = 'currentIBANMPSite';
const loggedInKey = 'loggedInMPSite';

var show_tutorial = true;
var auxDebugGUIshow = true;
const showTutorialKey = 'showTutorialMPSite';
// is a const key-value map better (sinnvollaer) than a bunch of constants?
const fistTimeMainSiteKey = 'firstTimeMainSiteMPSite'; // initial tutorial keys 
const firstTimeAcquireSiteKey = 'firstTimeAcquireMPSite';
const firstTimeViewSiteKey = 'firstTimeViewMPSite';
const firstTimeLandingNoLoginKey = 'firstTimeLandingNoLoginMPSite';
const firstTimeLandingLoginKey = 'firstTimeLandingLoginMPSite';
const firstTimeScrolledBottomKey = 'firstTimeScrolledBottomMPSite';
const firstTimeScrolledBottomNoPassKey = 'firstTimeScrolledBottomNoPassMPSite';
const firstTimeAcquireSearchKey = 'firstTimeAcquireSearchMPSite'; // 3
const firstTimeAcquireButtonClickKey = 'firstTimeAcquireButtonClickMPSite';
const firstTimeAcquireScrolledBottomKey = "firstTimeAcquireScrolledBottomMPSite";
const transitionToFirstViewKey = "transitionToFirstViewMPSite";
const viewIntroductionKey = "viewIntroductionMPSite";
const firstTimeViewSearchKey = "firstTimeViewSearchMPSite";
const firstViewSwipeRightKey = "firstViewSwipeRightMPSite";
const firstViewFromRightSwipeBackKey = "firstViewFromRightSwipeBackMPSite";
const firstViewSwipeLeftKey = "firstViewSwipeLeftMPSite";
const firstVerifyCodeAttemptKey = "firstVerifyCodeAttemptMPSite";
const fromViewToCreateKey = "fromViewToCreateMPSite";
const firstCreateSiteIntroductionKey = "firstCreateSiteIntroductionMPSite";
const firstPriceSliderTouchKey = "firstPriceSliderTouchMPSite";
const firstScrollToPreRequsitesCreateKey = "firstScrollToPreRequsitesCreateMPSite";
const firstCreatePreRequisiteAutoFoundKey = "firstCreatePreRequisiteAutoFoundMPSite";
const firstTimePublishPassKey = "firstTimePublishPassMPSite";
const afterFirstPublishBackToMainKey = "afterFirstPublishBackToMainMPSite";
const firstToAccountSettingsKey = "firstToAccountSettingsMPSite";
const firstTimeOnAcquisitionsKey = "firstTimeOnAcquisitionsMPSite";
const acquisitionPassCardScrollContainerTutorialKey = "acquisitionPassCardScrollContainerTutorialMPSite";
const firstOpenPaymentsScreenKey = "firstOpenPaymentsScreenMPSite";
const firstTutorialGenerateCodeKey = "firstTutorialGenerateCodeMPSite";
const firstTutorialTransferConfirmKey = "firstTutorialTransferConfirmMPSite";

var storageKeysList = [];

const animationMillisecondsStep = 20;
const tutorialPassTitle = 'Beach';

function tutorialActive() {
	if (localStorage.getItem(showTutorialKey) == 'true') return true;
	else return false;
}

function disableTutorial() {
	// iterate over keyList and set all keys of localStorage to false (not none)
	// .. no
	//show_tutorial = false;
	localStorage.setItem(showTutorialKey, false);
}

function enableTutorial() {
	localStorage.setItem(showTutorialKey, true);
}

function fillStorageKeysList() {
	if (storageKeysList.length == 0) {
		storageKeysList = [
			fistTimeMainSiteKey,
			firstTimeAcquireSiteKey,
			firstTimeViewSiteKey,
			firstTimeLandingNoLoginKey,
			firstTimeLandingLoginKey,
			firstTimeScrolledBottomKey,
			firstTimeScrolledBottomNoPassKey,
			firstTimeAcquireSearchKey,
			firstTimeAcquireButtonClickKey,
			firstTimeAcquireScrolledBottomKey,
			transitionToFirstViewKey,
			viewIntroductionKey,
			firstTimeViewSearchKey,
			firstViewSwipeRightKey,
			firstViewFromRightSwipeBackKey,
			firstViewSwipeLeftKey,
			firstVerifyCodeAttemptKey,
			fromViewToCreateKey,
			firstCreateSiteIntroductionKey,
			firstPriceSliderTouchKey,
			firstScrollToPreRequsitesCreateKey,
			firstCreatePreRequisiteAutoFoundKey,
			firstTimePublishPassKey,
			afterFirstPublishBackToMainKey,
			firstToAccountSettingsKey,
			firstTimeOnAcquisitionsKey,
			acquisitionPassCardScrollContainerTutorialKey,
			firstOpenPaymentsScreenKey,
			firstTutorialGenerateCodeKey,
			firstTutorialTransferConfirmKey
		];
	}
}

function resetAndEnableTutorial() {
	fillStorageKeysList();
	var keysList = storageKeysList;
	if (keysList.length == 0) {
		fillStorageKeysList();
		keysList = storageKeysList;
	}
	for (var i = 0; i < keysList.length; i++) {
		localStorage.removeItem(keysList[i]);
	}
	localStorage.setItem(showTutorialKey, true);
}

function resetTutorialUpTo(index) {
	// removes keys from the end going towards the beginning of the keys array
	fillStorageKeysList();
	if (storageKeysList.length > 0) {
		try {
			let fullLength = storageKeysList.length;
			var true_index = index;
			if (true_index >= fullLength) true_index = fullLength - 1;
			else if (true_index < 0) true_index = 0;

			for (var i = fullLength - 1; i >= true_index; i--) {
				localStorage.removeItem(storageKeysList[i]);
			}
		} catch (e) { }
	}
}

function skipTutorial() {
	fillStorageKeysList();
	if (storageKeysList.length > 0) {
		for (var i = 0; i < storageKeysList.length; i++) localStorage.setItem(storageKeysList[i], false);
	}
}

function executeTutorialChainStep(usingKey, previousKey, messageInitialWaitMillis, messageTitle, messageContent, stepAction) {
	if ((localStorage.getItem(usingKey) === null) && !(localStorage.getItem(previousKey) === null) && tutorialActive()) {
		dispatchAsyncTask(
			() => {
				createPopup(messageTitle, messageContent); // strictly speaking not ok. createPopup() is not defined in this scope. Rather pass a function reference as a parameter 
			},
			messageInitialWaitMillis,
			0
		);
		localStorage.setItem(usingKey, false);
		stepAction();
	}
}

function executeTutorialChainStepWithDefault(usingKey, previousKey, messageInitialWaitMillis, messageTitle, messageContent, stepAction, defaultAction) {
	if ((localStorage.getItem(usingKey) === null) && !(localStorage.getItem(previousKey) === null) && tutorialActive()) {
		dispatchAsyncTask(
			() => {
				createPopup(messageTitle, messageContent); // strictly speaking not ok. createPopup() is not defined in this scope. Rather pass a function reference as a parameter 
			},
			messageInitialWaitMillis,
			0
		);
		localStorage.setItem(usingKey, false);
		stepAction();
	} else {
		defaultAction();
	}
}

// when you call a new link, the history chain gets broken, and therefor all redirects must be nullified 
function nullifyRedirects(){
	localStorage.setItem(fromSettingsRedirectKey, redirectNo);
	localStorage.setItem(fromViewRedirectKey, redirectNo);
	localStorage.setItem(fromMainRedirectKey, redirectNo);
}

const transfersListAmount = 10;
const languageItaliano = '1';
const languageDeutsch = '2';
const languageEnglish = '3';

/**
 * 
 * @param {any} contents expects a list with the text option in each language
 * @returns the option corresponding to the current language, or last option as default
 */
function pickTextByLanguage(contents) {
	try {
		try {
			let currentLanguage = localStorage.getItem(languagePreferenceKey);
			return contents[parseInt(currentLanguage) - 1];
		} catch (e) {
			let defaultText = contents[contents.length - 1];
			return defaultText;
		}
	} catch (e) {
		return '';
	}
}

const savedUsernameKey = 'usernameMPSite';
const savedPasswordKey = 'passwordMPSite'
// das ist eigentlich unsicher: Ein crawler könnte den Browserspeicher nach diesen Schlüsseln untersuchen und somit die Logindaten von einem Nutzer klauen (vorrausgesetzt der Benutzer lässt zu, dass ihn ein crawler befällt).
const scanQRPassIDKey = 'scanQRPassIDMPSite';

const RESOURCE_EXCLUSION_PREFIX = "?EXCLUSION_PARAMETER";

var memorizedUserName = localStorage.getItem(savedUsernameKey);
var memorizedUserPassword = localStorage.getItem(savedPasswordKey);

function updateMemorizedUserCredentials(){
	memorizedUserName = localStorage.getItem(savedUsernameKey);
	memorizedUserPassword = localStorage.getItem(savedPasswordKey);
}

// meta
function sleepInBackground(millis){
	return new Promise(resolve => setTimeout(resolve, millis));			// 'await' means it blocks the current context until finished 
}

async function dispatchAsyncTask(task_function, initialSleepMillis, finalSleepMillis){
	await sleepInBackground(initialSleepMillis);
	task_function();
	await sleepInBackground(finalSleepMillis);
}

// you should only use this function if you expect task_timeout to not return imediatly 
function dispatchTimeoutTask(task_function, timeout_millis, onTimeout){

}

// console, .. debugging info
function enableDebugging() {
	console_output = true;
}
function disableDebugging() {
	console_output = false;
}
function console_info(content){
	if (console_output){
		console.log(content);
	}
}

// tools
function floorValue2Decimals(value){
	try{
		return Math.floor(parseFloat(value)*100)/100;
	}catch(e){
		return 0.0;
	}
}

// message data
async function decrypt_message(data){
	try{
		decrypted_message = data;
	}catch(e){

	}
}

function encrypt_message(data){
	var encrypted_message = data;
	try{

	}catch(e){

	}
	return encrypted_message;
}

function json_to_string(jsonObject){
	return JSON.stringify(jsonObject);
}

var last_dialog_number = -1;
function generateRandomDialogNumber(){
	var dialog_number = last_dialog_number;
	while(dialog_number == last_dialog_number){
		dialog_number = Math.floor(Math.random() * 10000) + 1;
	}
	last_dialog_number = dialog_number;
	return dialog_number;
}

// socket
function socket_established(){
	return (socket_connection !== null);
}

function socket_open(){
	if (socket_established()){
		if (socket_connection.readyState === WebSocket.OPEN){
			return true;
		}else{
			return false;
		}
	}else{
		return false;
	}
}

let scheduledProcedures = [] // only up to 2 scheduled procedures, becose with more than 2 the requests arent dialog_number-safe anymore. You can improve this by making sure that, z.B., for the last 10 used dialog_numbers no single number is the same 
async function executeScheduledProcedures(){
	await sleepInBackground(500);
	while (scheduledProcedures.length > 0){
		try{
			scheduledProcedures.shift()();
		}catch(e){
			console.log(`An error occured while trying to execute scheduled processes:\n${e.message}`);
		}
	}
}

// this function makes sure that the procedure() gets executed. If the connection doesnt exist at the time of invocation, procedure() gets scheduled to be executed as soon as the connection is reestablished 
function ensureDispatchOfProcedure(procedure){
	try{
		if (socket_open()){
			procedure();
		}else{
			scheduledProcedures.push(procedure);
		}
	}catch(e){
		console.error("Something went wrong during the communication procedure dispatch. ", e);
	}
}

var establishing_connection = false;

async function establishSocketConnection(){
	if (!establishing_connection){

		// if socket open, wait for initial send?
		var continue_execution = true;
		if (socket_established()){
			if (socket_connection.readyState === WebSocket.OPEN){
				continue_execution = false;
			}
		}

		if (continue_execution){

			establishing_connection = true;

			try{
				socket_connection.close();
			}catch(e){
				console.log("Cavolo, ho cercato di chiudere la connessione.");
				console.error(e.message);
			}

			try{
				console_info("Establish websocket connection.")
				socket_connection = new WebSocket("wss://" + SOCKET_DNS + ":" + String(SOCKET_COMMUNICATION_PORT));

				socket_connection.addEventListener('open', (event) => {
					console_info("Connection established.");
					executeScheduledProcedures();
				});

				socket_connection.addEventListener("close", (event) => {
					console_info("WebSocket connection closed");
				});

				socket_connection.addEventListener("error", (event) => {
					console.error("WebSocket error:", event);
					// console.log("Retry connection establishment.");
					// re-estblish connection procedure 
				});

				socket_connection.addEventListener("message", (event) => {
					decrypt_message(event.data);
					if (isTimeoutMessage){
						if (timeoutAcitve){
							on_message_receive(decrypted_message);
							timeoutAcitve = false;
						}
						// else: well, on_receive_timeout() has already been executed. Even if the message was received now, now it's too late to react on it. 
					}else{
						on_message_receive(decrypted_message);
					}
				});

				establishing_connection = false;

			}catch (e){
				await sleepInBackground(connect_attempt_pause_ms);
				establishSocketConnection();
			}
		}
	}
}

async function socket_send_message(data){
	try{
		if (socket_connection.readyState === WebSocket.OPEN){
			string_data = json_to_string(data);
			isTimeoutMessage = false;
			socket_connection.send(encrypt_message(string_data));
		}else{
			establishSocketConnection();
			// ma fin'ora non riprova a mandare il messaggio
		}
	}catch(e){
		console.log("Something in send message went wrong.");
	}
}

// da du messages noch nicht identifizierst, darfst du auch nicht mehrere timeout-messages parallel ausführen. 
async function socket_send_message_with_timeout(data, timeout_millis){
	isTimeoutMessage = true; // very primitve. Identifiziert nicht die Nachricht selbst, sondern agiert lediglich auf die nächste zu verschickende Nachricht 
	timeoutAcitve = true;
	dispatchAsyncTask(
		async ()=>{
			var initialTime = new Date().getTime();
			while (isTimeoutMessage && ((new Date().getTime()) - initialTime < timeout_millis) && timeoutAcitve){
				await sleepInBackground(300); // because JS is single-threaded, thread-blocking can only be achieved like this, by awaiting async contexts (.. which only works inside of async contexts .. deshalb ist auch sendVideoData() als async definiert) 
			}
			if (isTimeoutMessage){
				if (timeoutAcitve){
					on_receive_timeout();
				}
			}
			timeoutAcitve = false;
		}, 100, 0
	);

	try{
		if (socket_connection.readyState === WebSocket.OPEN){
			string_data = json_to_string(data);
			socket_connection.send(encrypt_message(string_data));
		}else{
			establishSocketConnection();
			// ma fin'ora non riprova a mandare il messaggio
		}
	}catch(e){
		console.log("Something in send message went wrong.");
	}
}

// tools 

// I would say, make also a recurrent (ever repeating) sequence of tasks for 'triggerTaskChain'
function triggerTaskChain(taskList, waitAfterFinishList){
	// waitAfterFinishList is expected to contain only integers, which represent milliseconds 
	try{
		index = 0;
		async function executeTask(){
			task = taskList[index]; // is the task blocking? .. Yes, Id say it's the caller's resoponsability to async stuff if it's necessary 
			taskEndWait = waitAfterFinishList[index];
			task(); // task must be an anonymous function object (lambda) 
			//while (!finished_execution){
			//	await sleepInBackground(200); // because JS is single-threaded, thread-blocking can only be achieved like this, by awaiting async contexts (.. which only works inside of async contexts .. deshalb ist auch sendVideoData() als async definiert) 
			//}
			await sleepInBackground(taskEndWait);
			index++;
			if (index < taskList.length){
				executeTask();
			}
		}
		executeTask();
	}catch(e){}
}

function executeContinuousIncrement(updateFunction, directional_factor, float_finish, float_current, amt_increment, millis_increment, finish_action) {
	var new_current = float_current + amt_increment;
	if (directional_factor * new_current > directional_factor * float_finish) {
		updateFunction(float_finish);
		finish_action();
	}
	else {
		updateFunction(new_current);
		dispatchAsyncTask(
			() => {
				executeContinuousIncrement(updateFunction, directional_factor, float_finish, new_current, amt_increment, millis_increment, finish_action);
			}, millis_increment, 0
		);
	}
}
function executeContinuousAction(updateFunction, rising, float_begin, float_finish, millis_duration, finish_action) {
	try {
		var range = float_finish - float_begin;
		var factor = 1;
		if (!rising) factor = -1;
		range = factor * range;
		let millis_increment = animationMillisecondsStep;
		let amt_increment = factor * parseFloat(range / millis_duration) * millis_increment;
		dispatchAsyncTask(() => {
			executeContinuousIncrement(updateFunction, factor, float_finish, float_begin, amt_increment, millis_increment, finish_action);
		}, 0, 0);
	} catch (e) { }
}


class FixedEaseInOutAnimation {
	constructor(updateFunction, float_begin, float_finish, finish_action) {
		// you may alter these values, until you get the desired scroll effect 
		this.pixelPerAnimationIncrement = 15;
		this.initialPixelPerAnimationIncrement = 1;
		this.animationMillisecondsStep = 10;
		this.fixedSpeedCycles = 5;
		this.fullSpeedUpDistance = 0; // fixedSpeedCycles * (((pixelPerAnimationIncrement + 1) * pixelPerAnimationIncrement) / 2);
		this.scroll_direction = 1;

		this.updateFunction = updateFunction;
		this.float_finish = float_finish;
		this.float_begin = float_begin;
		this.finish_action = finish_action;

		var range = float_finish - float_begin;
		if (float_begin > float_finish) {
			this.scroll_direction = -1;
			range = -range;
		}
		this.range_halving = range / 2;
		let minit = 1;
		let mfinal = 2;
		this.mode_initial = minit;
		this.mode_final = mfinal;
		this.max_cycles = 0;
	}

	run() {
		this.max_cycles = this.pixelPerAnimationIncrement - this.initialPixelPerAnimationIncrement;
		this.fullSpeedUpDistance = this.fixedSpeedCycles * (((this.pixelPerAnimationIncrement + this.initialPixelPerAnimationIncrement) * (this.pixelPerAnimationIncrement - this.initialPixelPerAnimationIncrement + 1)) / 2);
		dispatchAsyncTask(() => {
			this.scrollContinuousIncrementEaseInOut(this.float_begin, 0, this.mode_initial);
		}, 0, 0);
	}

	scrollContinuousIncrementEaseInOut(float_current, cycle_count, current_mode) {
		//console.log(cycle_count);
		this.updateFunction(float_current);
		let scrolled_amount = this.scroll_direction * (float_current - this.float_begin);
		//console.log(`scroll: ${scrolled_amount}`);
		if (current_mode == this.mode_initial) {
			if (scrolled_amount >= this.range_halving) {
				// switch to final mode
				let addPixelSpeed = (cycle_count - (cycle_count % this.fixedSpeedCycles)) / this.fixedSpeedCycles;
				dispatchAsyncTask(() => {
					this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * (this.initialPixelPerAnimationIncrement + addPixelSpeed), cycle_count, this.mode_final);
				}, this.animationMillisecondsStep, 0);
			} else {
				if (cycle_count >= this.fixedSpeedCycles * this.max_cycles) {
					// stop speeding uo / keep speed
					dispatchAsyncTask(() => {
						this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * this.pixelPerAnimationIncrement, cycle_count, current_mode);
					}, this.animationMillisecondsStep, 0);
				} else {
					// speed up
					let new_cycle_count = cycle_count + 1;
					let addPixelSpeed = (new_cycle_count - (new_cycle_count % this.fixedSpeedCycles)) / this.fixedSpeedCycles;
					dispatchAsyncTask(() => {
						this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * (this.initialPixelPerAnimationIncrement + addPixelSpeed), new_cycle_count, current_mode);
					}, this.animationMillisecondsStep, 0);
				}
			}
		} else {
			if (scrolled_amount >= 2 * this.range_halving) {
				this.updateFunction(this.float_finish);
				try {
					this.finish_action();
				} catch (e) { }
				// done
			} else {
				if (cycle_count <= 0) {
					// stop slowing down
					dispatchAsyncTask(() => {
						this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * this.initialPixelPerAnimationIncrement, cycle_count, current_mode);
					}, this.animationMillisecondsStep, 0);
				} else {
					if (this.scroll_direction * (this.float_finish - float_current) <= this.fullSpeedUpDistance + 0) {
						// slow down
						let new_cycle_count = cycle_count - 1;
						let addPixelSpeed = (new_cycle_count - (new_cycle_count % this.fixedSpeedCycles)) / this.fixedSpeedCycles;
						dispatchAsyncTask(() => {
							this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * (this.initialPixelPerAnimationIncrement + addPixelSpeed), new_cycle_count, current_mode);
						}, this.animationMillisecondsStep, 0);
					} else {
						// dont slow down / keep speed
						dispatchAsyncTask(() => {
							this.scrollContinuousIncrementEaseInOut(float_current + this.scroll_direction * this.pixelPerAnimationIncrement, cycle_count, current_mode);
						}, this.animationMillisecondsStep, 0);
					}
				}
			}
		}
	}

}



dispatchAsyncTask(() => {
	if (auxDebugGUIshow) {
		fillStorageKeysList();
		// Create a new div element
		let div = document.createElement('div');

		// Set the style properties
		div.style.position = 'fixed';
		div.style.display = 'flex';
		div.style.bottom = '30px';
		div.style.left = '30px';
		div.style.width = '100px';
		div.style.height = '30px';
		div.style.borderRadius = '18px';
		div.style.fontFamily = 'Urbanist';
		div.style.fontWeight = '700';
		div.style.background = 'orange';
		div.style.border = '3px solid purple';
		div.innerHTML = 'reset last';
		div.style.alignItems = 'center';
		div.style.justifyContent = 'center';
		div.style.cursor = 'pointer';
		div.style.zIndex = '62';

		div.addEventListener('click', () => {
			enableTutorial();
			resetTutorialUpTo(storageKeysList.length - 1);
			if (localStorage.getItem(storageKeysList[storageKeysList.length - 1]) === null) {
				div.style.background = '#00ff00';
				div.innerHTML = 'OK';
			}
		});

		// Append the div to the body
		document.body.appendChild(div);
	}
}, 200, 0);

// disable and enable user input during tutorial where necessary. Insb. tap, click und scroll.
// also disable click outside popup window during tutorial
