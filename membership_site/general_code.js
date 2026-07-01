// site names
const main_site_href = "/";

// socket logic

const SOCKET_COMMUNICATION_IP = ""; // wenn nicht statisch dann am besten sowieso dns benutzen 
const SOCKET_DNS = "memberpass.dynv6.net"; //"torcik.dynv6.net";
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
const fromSettingsRedirectKey = 'fromSettingsRedirectMPSite'; // page redirection keys 
const fromViewRedirectKey = 'fromViewRedirectMPSite';
const fromMainRedirectKey = 'fromMainRedirectMPSite';
const redirectYes = "redirect";
const redirectNo = "no redirect";
const loggedInKey = 'loggedInMPSite';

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
const currentIBANKey = 'currentIBANMPSite';

function executeTutorialChainStep(usingKey, previousKey, messageInitialWaitMillis, messageTitle, messageContent, stepAction) {
	if ((localStorage.getItem(usingKey) === null) && !(localStorage.getItem(previousKey) === null)) {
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

// console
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
