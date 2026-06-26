// lấy dữ liệu đề từ localStorage

let questions = JSON.parse(
    localStorage.getItem("quizData")
) || [];



let current = 0;


let userAnswers = {};


let questionStatus = {};


let submitted = false;



console.log(
    "Số câu nhận được:",
    questions.length
);



// nếu có dữ liệu mới chạy

if(questions.length > 0){

    renderQuestion();

    createQuestionList();

}
else{


    alert(
        "Không có câu hỏi"
    );


}

// ======================
// HIỂN THỊ CÂU HỎI
// ======================
// Đảo câu hỏi nếu được chọn
if (localStorage.getItem("shuffleQuestions") === "true") {
    shuffleQuestions();
}

// Đảo đáp án nếu được chọn
if (localStorage.getItem("shuffleAnswers") === "true") {
    shuffleAllAnswers();
}

renderQuestion();
createQuestionList();




function renderQuestion(){


    let q = questions[current];


    let html = `

    <div class="card">


    <h2>
    Câu ${q.id}
    </h2>


    <p>
        ${q.question}
        </p>


        ${
        q.images && q.images.length > 0

        ?

        q.images.map(img => `

        <img 

        src="/static/images/${img}"

        style="
        max-width:700px;
        display:block;
        margin:20px auto;
        border-radius:10px;
        ">

        `).join("")

        :

        ""

        }

    `;



    q.options.forEach((a,index)=>{


        let checked = "";


        if(
            userAnswers[q.id] == index
        ){

            checked = "checked";

        }



        let result="";



        if(submitted){


            if(index == q.answer){

                result=" ✅";

            }


            if(
                userAnswers[q.id] == index &&
                index != q.answer
            ){

                result=" ❌";

            }


        }




        html += `


        <div class="answer">


        <label>


        <input

        type="radio"

        name="answer"

        value="${index}"

        ${checked}

        ${submitted ? "disabled":""}


        onchange="selectAnswer(${q.id},${index})"


        >


        ${a}

        ${result}


        </label>


        </div>


        `;


    });



    html += `

    <div id="checkResult"></div>

    </div>

    `;



    document.getElementById(
        "questionArea"
    ).innerHTML = html;



}






// ======================
// CHỌN ĐÁP ÁN
// ======================


function selectAnswer(id,index){

    if(submitted)
        return;

    let q = questions[current];

    let div = document.getElementById(
        "checkResult"
    );

    // ĐÚNG
    if(index == q.answer){

        userAnswers[id] = index;

        questionStatus[id] = "correct";

        updateButtons();

        div.innerHTML = `
            <div class="correct">
                ✅ Chính xác
            </div>
        `;

        setTimeout(() => {

            if(current < questions.length - 1){

                current++;

                renderQuestion();

            }else{

                document.getElementById(
                    "checkResult"
                ).innerHTML = `
                    <div class="correct">
                        🎉 Hoàn thành đề
                    </div>
                `;
            }

        }, 700);

    }

    // SAI
    else{

        div.innerHTML = `
            <div class="wrong">

                ❌ Sai

                <br><br>

                Đáp án đúng:

                <b>${q.options[q.answer]}</b>

                <br><br>

                Hãy chọn lại.

            </div>
        `;

    }

}





// ======================
// KIỂM TRA 1 CÂU
// ======================


function checkCurrentQuestion(){



    let q = questions[current];

    let user = userAnswers[q.id];



    let div =
    document.getElementById(
        "checkResult"
    );



    if(user === undefined){


        div.innerHTML =
        `

        <div class="warning">

        ⚠ Chưa chọn đáp án

        </div>

        `;


        return;

    }




    if(user == q.answer){


        div.innerHTML =

        `

        <div class="correct">

        ✅ Chính xác

        </div>

        `;



    }

    else{


        div.innerHTML =

        `

        <div class="wrong">


        ❌ Sai


        <br>


        Bạn chọn:

        ${q.options[user]}


        <br>


        Đúng:

        ${q.options[q.answer]}


        </div>


        `;


    }


}







// ======================
// DANH SÁCH CÂU HỎI
// ======================



function createQuestionList(){


    let html="";


    questions.forEach((q,index)=>{


        html +=


        `


        <button


        id="btn${q.id}"


        class="question-btn notdone"



        onclick="goQuestion(${index})"


        >

        ${q.id}

        </button>


        `;


    });



    document.getElementById(
        "questionList"
    ).innerHTML = html;



}







function goQuestion(index){


    current=index;


    renderQuestion();


}







// ======================
// MÀU CÂU HỎI
// ======================


function updateButtons(){



    questions.forEach(q=>{


        let btn =
        document.getElementById(
            "btn"+q.id
        );



        if(!btn)
            return;



        btn.className =
        "question-btn";



        if(!questionStatus[q.id]){


            btn.classList.add(
                "notdone"
            );


        }


        else{


            btn.classList.add(
                questionStatus[q.id]
            );


        }



    });


}







// ======================
// CÂU TIẾP THEO
// ======================


function nextQuestion(){


    if(
        current < questions.length-1
    ){


        current++;

        renderQuestion();


    }


}





function prevQuestion(){


    if(current>0){


        current--;

        renderQuestion();


    }


}







// ======================
// NỘP BÀI
// ======================



function submitQuiz(){



    let score=0;



    submitted=true;



    questions.forEach(q=>{


        if(
            userAnswers[q.id]
            ==
            q.answer
        ){


            score++;


            questionStatus[q.id]="correct";


        }

        else{


            questionStatus[q.id]="wrong";


        }


    });



    updateButtons();



    document.getElementById(
        "result"
    ).innerHTML =


    `


    <h2>

    Điểm:

    ${score}/${questions.length}


    </h2>


    `;



    renderQuestion();


}







// ======================
// LÀM LẠI
// ======================



function resetQuiz(){


    if(
        !confirm(
        "Bạn muốn làm lại?"
        )
    )
    return;



    current=0;


    userAnswers={};


    questionStatus={};


    submitted=false;



    document.getElementById(
        "result"
    ).innerHTML="";



    updateButtons();



    renderQuestion();


}







// ======================
// TIMER
// ======================


let totalSeconds = 3600;


setInterval(()=>{


    if(totalSeconds<=0)
        return;



    totalSeconds--;



    let m =
    Math.floor(
        totalSeconds/60
    );


    let s =
    totalSeconds%60;



    document.getElementById(
        "timer"
    ).innerHTML =


    m + ":" +

    String(s).padStart(2,"0");



},1000);
document.addEventListener("keydown", function(e){

    // Mũi tên phải = câu tiếp theo
    if(e.key === "ArrowRight"){

        nextQuestion();
    }

    // Mũi tên trái = câu trước
    if(e.key === "ArrowLeft"){

        prevQuestion();
    }

});
function shuffleQuestions() {

    for (let i = questions.length - 1; i > 0; i--) {

        const j = Math.floor(
            Math.random() * (i + 1)
        );

        [questions[i], questions[j]] =
        [questions[j], questions[i]];
    }

}
function shuffleAllAnswers() {

    questions.forEach(q => {

        let arr = q.options.map((text, index) => ({
            text,
            oldIndex: index
        }));

        for (let i = arr.length - 1; i > 0; i--) {

            const j = Math.floor(
                Math.random() * (i + 1)
            );

            [arr[i], arr[j]] =
            [arr[j], arr[i]];
        }

        q.answer = arr.findIndex(
            item => item.oldIndex === q.answer
        );

        q.options = arr.map(
            item => item.text
        );

    });

}
